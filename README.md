# Command & Control App (CCA)

This simple python app allows you to create tasks list which will be executing on each machine that is in given cluster.
Each task from the task list will be executed only after the previous tasked finished on given machine. However,
execution of tasks between machines of the same cluster is independent therefore tasks run in parallel to achieve higher
performance. To connect to those servers this app relays on ssh connection therefore it's importnat to have propely set
useranme, private and public keys between this host where app runs and all the servers.

## Definitions:

**Cluster** - Finite group of machines that is referenced by unique name

**Task** - String that can be executed by running in bash

## Prerequisites

It is necessary to have 2 input files and ssh key par:

### playbook.yaml

- single correctly formated YAML file
- replace example in the root directory of the project or add path to `.env`
- example below:

```text
---
- hosts: dbservers
    tasks:
    
    - name: Server uptime
        bash: uptime
    - name: Server disk usage
        bash: du -h
- hosts: webservers
    tasks:
    
    - name: Start of the measurement 
        bash: date
    - name: Rest for 5 seconds
        bash: sleep 5
    - name: End of the measurement 
        bash: date
```

### hosts

- located at `/etc/playbook/hosts` or path needs to be defined in `.env`
- example below:

```text
[webservers]
foo.example.com
bar.example.com

[dbservers]
one.example.com
two.example.com
three.example.com
```

### rsa_key.pub

- must be added to all servers `~/.ssh/authorized_keys` before the first use

### rsa_key

- must be in the root directory of the project or the path must be updated in `.env` file


### .env

- update your username for ssh connection before first use

## Run application

To run application simple pull from Git repo and install dependencies and execute script from project root directory:

```shell
git clone https://github.com/danyk20/CCA.git
cd CCA
pip install -r requirements.txt
python3 app.py
```


### Requirements

- Python 3.12+

