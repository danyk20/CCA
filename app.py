import os
from collections import defaultdict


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