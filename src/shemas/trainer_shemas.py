from pydantic import BaseModel


class TrainerDto(BaseModel):
    user_id: int
    login: str
    first_name: str
    last_name: str
    phone: str
    photo_base64: str | None
    specialization: str
    experience_years: int
    bio: str
    achievements: str
    rating: float


class CreateTrainerRequest(BaseModel):
    login: str
    password: str
    first_name: str
    last_name: str
    phone: str
    photo_base64: str | None = None
    specialization: str
    experience_years: int
    bio: str
    achievements: str
    rating: float


class UpdateTrainerRequest(BaseModel):
    login: str
    first_name: str
    last_name: str
    phone: str
    photo_base64: str | None = None
    specialization: str
    experience_years: int
    bio: str
    achievements: str
    rating: float


