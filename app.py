import asyncio
import logging
import os
from collections import defaultdict

import asyncssh
import yaml
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

TIMEOUT = 300 # in seconds per task

class Domain:
    """
    Singleton with domain of all servers and their cluster
    """
    _hosts: dict[str, list[str]] = None

    @staticmethod
    def parse_hosts(file_path: str = "/etc/playbook/hosts") -> dict[str, list[str]]:
        """
        Parsing hosts from file

        :param file_path: path to hosts file (default: /etc/playbook/hosts)
        :return: parsed hosts in dictionary
        """
        hosts: dict[str, list[str]] = defaultdict(list)
        if os.getenv("HOSTS_PATH"):
            file_path = os.getenv("HOSTS_PATH")
        cluster_name: str = ""
        with open(file_path) as hosts_stream:
            for line in hosts_stream:
                value = line.strip()
                if value.startswith("[") and value.endswith("]"):
                    cluster_name = value[1:-1]
                elif value:
                    hosts[cluster_name].append(value)
        return hosts

    @classmethod
    def get_hosts(cls) -> dict[str, list[str]]:
        """
        Singleton init and then return the same value during the whole lifetime

        :return: parsed hosts in dictionary
        """
        if cls._hosts is None:
            cls._hosts = cls.parse_hosts()
        return cls._hosts

    @classmethod
    def get_server_cluster(cls, name: str) -> list[str]:
        """
        Get all serves in a cluster by name

        :param name: cluster name
        :return: list of servers
        """
        return cls.get_hosts()[name] if name in cls.get_hosts() else []

class Task:
    """
    Simple representation of an executable task that can be run in bash and has some name description
    """

    def __init__(self, name: str, execute: str) -> None:
        self.name: str = name
        self.executable: str = execute

    def __str__(self) -> str:
        return self.executable + " # " + self.name

    def __repr__(self) -> str:
        return str(self)

class Schedule:
    """
    Schedule is represented by a list of consecutive tasks which will be executed on all machines that are members of
    the cluster after calling perform_all_tasks
    """

    def __init__(self, name: str) -> None:
        self.tasks: list[Task] = []
        self.name: str = name

    def __str__(self) -> str:
        return str(Domain.get_server_cluster(self.name)) + " : " + str(self.tasks)

    def __repr__(self) -> str:
        return str(self)

    def add_task(self, name: str, execute: str) -> None:
        self.tasks.append(Task(name, execute))

    async def perform_all_tasks(self, printable: bool = True) -> None:
        """
        Executing synchronous tasks on all servers asynchronously -> Second task will start only after the first one has
        finished on given server but all servers execute their tasks in parallel (Independence from each other)

        :param printable: weather should be stdout printed or not
        :return: None
        """
        servers: list[str] = Domain.get_server_cluster(self.name)
        for server in servers:
            try:
                async with asyncssh.connect(server, username=os.getenv("CCA_USERNAME"),
                                            client_keys=[os.getenv("CCA_RSA_KEY_PATH")]) as conn:
                    for task in self.tasks:
                        try:
                            result = await conn.run(task.executable, check=True, timeout=TIMEOUT)
                        except asyncio.TimeoutError:
                            logger.error(f'Process "{task.executable}" timed out after {TIMEOUT} seconds')
                        except asyncssh.ProcessError as exc:
                            logger.error(f'Process "{task.executable}" exited with status {exc.exit_status}')
                            if exc.stderr:
                                logger.error(exc.stderr)

                        else:
                            if printable:
                                print(result.stdout, end="")
            except (OSError, asyncssh.ProcessError) as e:
                logger.error(f'Connection to {server} failed because: {e.strerror}')
            except Exception as exc:
                logger.error(f'Unexpected exception happened when connecting to {server} failed because: {str(exc)}')


def parse_schedules(file_path: str = "playbook.yaml") -> list[Schedule]:
    """
    Parse the playbook as YAML file and return a list of Schedules

    :param file_path: path to playbook file
    :return: list of Schedules
    """
    parsed_schedules: list[Schedule] = []
    if os.getenv("PLAYBOOK_PATH"):
        file_path = os.getenv("PLAYBOOK_PATH")

    playbook = None
    with open(file_path) as playbook_stream:
        try:
            playbook = yaml.safe_load(playbook_stream)
        except yaml.YAMLError as exc:
            logger.error(f'Unable to parse playbook file {file_path} because: {str(exc)}')
            exit(1)

    for instructions in playbook:
        current_schedule = Schedule(instructions["hosts"])
        tasks: list[dict[str, str]] = instructions["tasks"]
        for task in tasks:
            current_schedule.add_task(task["name"], task["bash"])
        parsed_schedules.append(current_schedule)

    return parsed_schedules

async def main() -> None:
    """
    Loads environment variables and then pars all input files before all task are executed asynchronously

    :return: None
    """
    load_dotenv()
    schedules: list[Schedule] = parse_schedules()
    await asyncio.gather(*(schedule.perform_all_tasks() for schedule in schedules))

if __name__ == "__main__":
        asyncio.run(main())