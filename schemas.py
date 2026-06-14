from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class GhostHistory(BaseModel):
    ghost_wpm: int
    total_contributing_scores: int
    triggered_by_session_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None


class ReadGhostHistory(BaseModel):
    ghost_wpm: int
    total_contributing_scores: int
    triggered_by_session_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GhostState(BaseModel):
    wpm: int
    total_contributing_scores: int
    updated_by_session_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadGhostState(BaseModel):
    wpm: int
    total_contributing_scores: int
    updated_by_session_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RaceSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    prompt_id: int
    wpm: int
    accuracy: float
    ghost_wpm_at_time: int
    beat_ghost: int
    created_at_dt: Optional[Any]=None


class ReadRaceSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    prompt_id: int
    wpm: int
    accuracy: float
    ghost_wpm_at_time: int
    beat_ghost: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TextPrompts(BaseModel):
    content: str
    word_count: int
    category: str
    active: int


class ReadTextPrompts(BaseModel):
    content: str
    word_count: int
    category: str
    active: int
    class Config:
        from_attributes = True


class UserStats(BaseModel):
    user_id: int
    personal_best_wpm: int
    total_races: int
    ghost_wins: int
    updated_at_dt: Optional[Any]=None


class ReadUserStats(BaseModel):
    user_id: int
    personal_best_wpm: int
    total_races: int
    ghost_wins: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRaceSessions(BaseModel):
    user_id: Optional[int]=None
    prompt_id: int = Field(...)
    wpm: int = Field(...)
    accuracy: Any = Field(...)
    ghost_wpm_at_time: int = Field(...)
    beat_ghost: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRaceSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    prompt_id: int = Field(...)
    wpm: int = Field(...)
    accuracy: Any = Field(...)
    ghost_wpm_at_time: int = Field(...)
    beat_ghost: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTextPrompts(BaseModel):
    content: str = Field(..., max_length=100)
    word_count: int = Field(...)
    category: str = Field(..., max_length=50)
    active: int = Field(...)

    class Config:
        from_attributes = True



class PostGhostState(BaseModel):
    wpm: Union[int, float] = Field(...)
    total_contributing_scores: Union[int, float] = Field(...)
    updated_by_session_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostStateId(BaseModel):
    id: str = Field(..., max_length=100)
    wpm: Union[int, float] = Field(...)
    total_contributing_scores: Union[int, float] = Field(...)
    updated_by_session_id: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTextPromptsId(BaseModel):
    id: str = Field(..., max_length=100)
    content: str = Field(..., max_length=100)
    word_count: Union[int, float] = Field(...)
    category: str = Field(..., max_length=50)
    active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostUserStats(BaseModel):
    user_id: Union[int, float] = Field(...)
    personal_best_wpm: Union[int, float] = Field(...)
    total_races: Union[int, float] = Field(...)
    ghost_wins: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    personal_best_wpm: Union[int, float] = Field(...)
    total_races: Union[int, float] = Field(...)
    ghost_wins: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGhostHistory(BaseModel):
    ghost_wpm: Union[int, float] = Field(...)
    total_contributing_scores: Union[int, float] = Field(...)
    triggered_by_session_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGhostHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    ghost_wpm: Union[int, float] = Field(...)
    total_contributing_scores: Union[int, float] = Field(...)
    triggered_by_session_id: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRaceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_race_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRaceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_race_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTextPromptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_text_prompts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTextPromptsIdQueryParams(BaseModel):
    """Query parameter validation for get_text_prompts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostStateIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostStateIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGhostHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_ghost_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGhostHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_ghost_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
