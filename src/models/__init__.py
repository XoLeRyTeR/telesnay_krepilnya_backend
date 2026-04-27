from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

from .user import User
from .admin import Admin
from .client import Client
from .trainer import Trainer
from .trainer_request import TrainerRequest
from .training import Training
from .tariff import Tariff
from .action_log import ActionLog
