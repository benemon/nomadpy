# generated from surface.json: file=task_sched.go

from __future__ import annotations

from dataclasses import dataclass

from .models import Model


@dataclass
class TaskSchedule(Model):
    """TaskSchedule mirrors [api.TaskSchedule](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#TaskSchedule)."""
    cron: TaskScheduleCron | None = None


@dataclass
class TaskScheduleCron(Model):
    """TaskScheduleCron mirrors [api.TaskScheduleCron](https://pkg.go.dev/github.com/hashicorp/nomad/api@v0.0.0-20261102183041-8384458dc8ac#TaskScheduleCron)."""
    start: str = ""
    end: str = ""
    timezone: str = ""

# end generated
