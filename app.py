import os
from collections import defaultdict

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