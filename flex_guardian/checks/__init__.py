"""The built-in check set. There is deliberately no dynamic plugin loading."""

from . import dependencies, docker, node, secrets, workflows

CHECKS = (secrets.check, dependencies.check, docker.check, node.check, workflows.check)
