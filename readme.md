# ise-create-guest-user

[![published](https://static.production.devnetcloud.com/codeexchange/assets/images/devnet-published.svg)](https://developer.cisco.com/codeexchange/github/repo/vagner-instructor/ise-create-guest-user)

# Cisco ISE Python Script for Guest Account creation

The Cisco ISE Python Script for Guest Account creation in this repository requests two accounts to be created in the Cisco ISE, it also needs the port 9060 to be opened. The following products are being used:

- Cisco ISE 3.4


This repository shows a simple example creating a Guest Account in the Cisco ISE

![Cisco ISE](./images/ISE-logo.png)

This repository contains a small python code [example workflow](./code/create-guest-user.py). 

First - The python requests ISE IP

Second - It requests admin username with API access

Third - It requests sponsor username with API access

Forth - It requests guest information


## Installation

Clone the repo
```bash
git clone https://github.com/vagner-instructor/ise-create-guest-user.git
```

Go to your project folder
```bash
cd ise-guest-user
```

### Pre-requisites

ISE API services - please follow up https://www.youtube.com/watch?v=rRVNziufelw

ISE Admin and Sponsor usernames

Guest Information

. Python libs:

requests

requests.auth import HTTPBasicAuth

datetime

json

urllib3

getpass


## How to test the remediation module

Run the script
```bash
python3.13 create-guest-user.py
```

Reply the questions as prompted

## References

* [Cisco ISE API Documentation]([https://www.cisco.com/c/en/us/td/docs/security/firepower/tetration/quick-start/guide/fmc-rm-sw-qsg.html](https://developer.cisco.com/docs/identity-services-engine/v1/guestuser/))



### DevNet Sandbox

https://devnetsandbox.cisco.com/DevNet/catalog/cisco-ise

## Caveats

Please note that the script provided in this repository is a sample module.
Although it provides a minimum viable module that provides the functionality as described above,
it is not ready for use in a production network.

Additional development would be required to meet necessary functional and non-functional
requirements for any customer environment before the module can be used in a production network.

## Getting help

If you have questions, concerns, bug reports, vulnerability, etc., please create an issue against this repository.

## Author(s)

This project was written and is maintained by the following individual(s):

* Vagner Silva

## OpenSSF Best Practices
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/9715/badge)](https://www.bestpractices.dev/projects/9715)


## Credit(s)

* Wallace Serafim








