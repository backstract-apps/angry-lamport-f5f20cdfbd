from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwbXRlamFzaHdpbmkub3JjaGFyZHNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiOWYwNzU1MDU3ZDM3NDc5ZGE0MzM4MGY1N2E4ZTQ1ODgiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiVGVqYXNod2luaVBhc3VwdWxldGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIwNTE1MTIsICJleHBpcnlfdGltZSI6IDE3ODIwNTE1MTJ9ftMCrgrY4rCtOaLmkJAqk907AfZ2lrhg0GiNlyXawZkZOO7BoFR9La00gQ7CUoL6IjXdnmhbZ5aULfw9XWtFDg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_95e7e3ce64e4468d90db1f244980ce98",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-OhevWuOQ0nS63hKgGcB7umvyKtOFiSPuNV2IyXAHDw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_ghost_history(
    request: Request,
    db: Session,
):

    query = db.query(models.GhostHistory)

    ghost_history_all = query.all()
    ghost_history_all = (
        [new_data.to_dict() for new_data in ghost_history_all]
        if ghost_history_all
        else ghost_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_history_all": ghost_history_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_ghost_state(
    request: Request,
    db: Session,
):

    query = db.query(models.GhostState)

    ghost_state_all = query.all()
    ghost_state_all = (
        [new_data.to_dict() for new_data in ghost_state_all]
        if ghost_state_all
        else ghost_state_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_all": ghost_state_all},
    }
    return res


async def get_race_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.RaceSessions)

    race_sessions_all = query.all()
    race_sessions_all = (
        [new_data.to_dict() for new_data in race_sessions_all]
        if race_sessions_all
        else race_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_sessions_all": race_sessions_all},
    }
    return res


async def get_text_prompts(
    request: Request,
    db: Session,
):

    query = db.query(models.TextPrompts)

    text_prompts_all = query.all()
    text_prompts_all = (
        [new_data.to_dict() for new_data in text_prompts_all]
        if text_prompts_all
        else text_prompts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"text_prompts_all": text_prompts_all},
    }
    return res


async def get_race_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RaceSessions)
    query = query.filter(and_(models.RaceSessions.id == id))

    race_sessions_one = query.first()

    race_sessions_one = (
        (
            race_sessions_one.to_dict()
            if hasattr(race_sessions_one, "to_dict")
            else vars(race_sessions_one)
        )
        if race_sessions_one
        else race_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_sessions_one": race_sessions_one},
    }
    return res


async def post_race_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostRaceSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    prompt_id: Union[int, float] = raw_data.prompt_id
    wpm: Union[int, float] = raw_data.wpm
    accuracy: float = raw_data.accuracy
    ghost_wpm_at_time: Union[int, float] = raw_data.ghost_wpm_at_time
    beat_ghost: Union[int, float] = raw_data.beat_ghost
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "wpm": wpm,
        "user_id": user_id,
        "accuracy": accuracy,
        "prompt_id": prompt_id,
        "beat_ghost": beat_ghost,
        "created_at_dt": created_at_dt,
        "ghost_wpm_at_time": ghost_wpm_at_time,
    }
    new_race_sessions = models.RaceSessions(**record_to_be_added)
    db.add(new_race_sessions)
    db.commit()
    db.refresh(new_race_sessions)
    race_sessions_inserted_record = new_race_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_sessions_inserted_record": race_sessions_inserted_record},
    }
    return res


async def put_race_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRaceSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    prompt_id: Union[int, float] = raw_data.prompt_id
    wpm: Union[int, float] = raw_data.wpm
    accuracy: float = raw_data.accuracy
    ghost_wpm_at_time: Union[int, float] = raw_data.ghost_wpm_at_time
    beat_ghost: Union[int, float] = raw_data.beat_ghost
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RaceSessions)
    query = query.filter(and_(models.RaceSessions.id == id))
    race_sessions_edited_record = query.first()

    if race_sessions_edited_record:
        for key, value in {
            "id": id,
            "wpm": wpm,
            "user_id": user_id,
            "accuracy": accuracy,
            "prompt_id": prompt_id,
            "beat_ghost": beat_ghost,
            "created_at_dt": created_at_dt,
            "ghost_wpm_at_time": ghost_wpm_at_time,
        }.items():
            setattr(race_sessions_edited_record, key, value)

        db.commit()

        db.refresh(race_sessions_edited_record)

        race_sessions_edited_record = (
            race_sessions_edited_record.to_dict()
            if hasattr(race_sessions_edited_record, "to_dict")
            else vars(race_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_sessions_edited_record": race_sessions_edited_record},
    }
    return res


async def delete_race_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RaceSessions)
    query = query.filter(and_(models.RaceSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        race_sessions_deleted = record_to_delete.to_dict()
    else:
        race_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_sessions_deleted": race_sessions_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_text_prompts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TextPrompts)
    query = query.filter(and_(models.TextPrompts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        text_prompts_deleted = record_to_delete.to_dict()
    else:
        text_prompts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"text_prompts_deleted": text_prompts_deleted},
    }
    return res


async def get_text_prompts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TextPrompts)
    query = query.filter(and_(models.TextPrompts.id == id))

    text_prompts_one = query.first()

    text_prompts_one = (
        (
            text_prompts_one.to_dict()
            if hasattr(text_prompts_one, "to_dict")
            else vars(text_prompts_one)
        )
        if text_prompts_one
        else text_prompts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"text_prompts_one": text_prompts_one},
    }
    return res


async def post_text_prompts(
    request: Request,
    db: Session,
    raw_data: schemas.PostTextPrompts,
):
    content: str = raw_data.content
    word_count: Union[int, float] = raw_data.word_count
    category: str = raw_data.category
    active: Union[int, float] = raw_data.active

    record_to_be_added = {
        "active": active,
        "content": content,
        "category": category,
        "word_count": word_count,
    }
    new_text_prompts = models.TextPrompts(**record_to_be_added)
    db.add(new_text_prompts)
    db.commit()
    db.refresh(new_text_prompts)
    text_prompts_inserted_record = new_text_prompts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"text_prompts_inserted_record": text_prompts_inserted_record},
    }
    return res


async def get_ghost_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))

    ghost_state_one = query.first()

    ghost_state_one = (
        (
            ghost_state_one.to_dict()
            if hasattr(ghost_state_one, "to_dict")
            else vars(ghost_state_one)
        )
        if ghost_state_one
        else ghost_state_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_one": ghost_state_one},
    }
    return res


async def post_ghost_state(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostState,
):
    wpm: Union[int, float] = raw_data.wpm
    total_contributing_scores: Union[int, float] = raw_data.total_contributing_scores
    updated_by_session_id: Union[int, float] = raw_data.updated_by_session_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "wpm": wpm,
        "updated_at_dt": updated_at_dt,
        "updated_by_session_id": updated_by_session_id,
        "total_contributing_scores": total_contributing_scores,
    }
    new_ghost_state = models.GhostState(**record_to_be_added)
    db.add(new_ghost_state)
    db.commit()
    db.refresh(new_ghost_state)
    ghost_state_inserted_record = new_ghost_state.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_inserted_record": ghost_state_inserted_record},
    }
    return res


async def put_ghost_state_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostStateId,
):
    id: str = raw_data.id
    wpm: Union[int, float] = raw_data.wpm
    total_contributing_scores: Union[int, float] = raw_data.total_contributing_scores
    updated_by_session_id: Union[int, float] = raw_data.updated_by_session_id
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))
    ghost_state_edited_record = query.first()

    if ghost_state_edited_record:
        for key, value in {
            "id": id,
            "wpm": wpm,
            "updated_at_dt": updated_at_dt,
            "updated_by_session_id": updated_by_session_id,
            "total_contributing_scores": total_contributing_scores,
        }.items():
            setattr(ghost_state_edited_record, key, value)

        db.commit()

        db.refresh(ghost_state_edited_record)

        ghost_state_edited_record = (
            ghost_state_edited_record.to_dict()
            if hasattr(ghost_state_edited_record, "to_dict")
            else vars(ghost_state_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_edited_record": ghost_state_edited_record},
    }
    return res


async def get_user_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.UserStats)

    user_stats_all = query.all()
    user_stats_all = (
        [new_data.to_dict() for new_data in user_stats_all]
        if user_stats_all
        else user_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_all": user_stats_all},
    }
    return res


async def get_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))

    user_stats_one = query.first()

    user_stats_one = (
        (
            user_stats_one.to_dict()
            if hasattr(user_stats_one, "to_dict")
            else vars(user_stats_one)
        )
        if user_stats_one
        else user_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_one": user_stats_one},
    }
    return res


async def put_text_prompts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTextPromptsId,
):
    id: str = raw_data.id
    content: str = raw_data.content
    word_count: Union[int, float] = raw_data.word_count
    category: str = raw_data.category
    active: Union[int, float] = raw_data.active

    query = db.query(models.TextPrompts)
    query = query.filter(and_(models.TextPrompts.id == id))
    text_prompts_edited_record = query.first()

    if text_prompts_edited_record:
        for key, value in {
            "id": id,
            "active": active,
            "content": content,
            "category": category,
            "word_count": word_count,
        }.items():
            setattr(text_prompts_edited_record, key, value)

        db.commit()

        db.refresh(text_prompts_edited_record)

        text_prompts_edited_record = (
            text_prompts_edited_record.to_dict()
            if hasattr(text_prompts_edited_record, "to_dict")
            else vars(text_prompts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"text_prompts_edited_record": text_prompts_edited_record},
    }
    return res


async def post_user_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserStats,
):
    user_id: Union[int, float] = raw_data.user_id
    personal_best_wpm: Union[int, float] = raw_data.personal_best_wpm
    total_races: Union[int, float] = raw_data.total_races
    ghost_wins: Union[int, float] = raw_data.ghost_wins
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "ghost_wins": ghost_wins,
        "total_races": total_races,
        "updated_at_dt": updated_at_dt,
        "personal_best_wpm": personal_best_wpm,
    }
    new_user_stats = models.UserStats(**record_to_be_added)
    db.add(new_user_stats)
    db.commit()
    db.refresh(new_user_stats)
    user_stats_inserted_record = new_user_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_inserted_record": user_stats_inserted_record},
    }
    return res


async def put_user_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    personal_best_wpm: Union[int, float] = raw_data.personal_best_wpm
    total_races: Union[int, float] = raw_data.total_races
    ghost_wins: Union[int, float] = raw_data.ghost_wins
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))
    user_stats_edited_record = query.first()

    if user_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "ghost_wins": ghost_wins,
            "total_races": total_races,
            "updated_at_dt": updated_at_dt,
            "personal_best_wpm": personal_best_wpm,
        }.items():
            setattr(user_stats_edited_record, key, value)

        db.commit()

        db.refresh(user_stats_edited_record)

        user_stats_edited_record = (
            user_stats_edited_record.to_dict()
            if hasattr(user_stats_edited_record, "to_dict")
            else vars(user_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_edited_record": user_stats_edited_record},
    }
    return res


async def delete_ghost_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostState)
    query = query.filter(and_(models.GhostState.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_state_deleted = record_to_delete.to_dict()
    else:
        ghost_state_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_state_deleted": ghost_state_deleted},
    }
    return res


async def delete_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserStats)
    query = query.filter(and_(models.UserStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_stats_deleted = record_to_delete.to_dict()
    else:
        user_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_stats_deleted": user_stats_deleted},
    }
    return res


async def get_ghost_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostHistory)
    query = query.filter(and_(models.GhostHistory.id == id))

    ghost_history_one = query.first()

    ghost_history_one = (
        (
            ghost_history_one.to_dict()
            if hasattr(ghost_history_one, "to_dict")
            else vars(ghost_history_one)
        )
        if ghost_history_one
        else ghost_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_history_one": ghost_history_one},
    }
    return res


async def post_ghost_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostGhostHistory,
):
    ghost_wpm: Union[int, float] = raw_data.ghost_wpm
    total_contributing_scores: Union[int, float] = raw_data.total_contributing_scores
    triggered_by_session_id: Union[int, float] = raw_data.triggered_by_session_id
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "ghost_wpm": ghost_wpm,
        "recorded_at_dt": recorded_at_dt,
        "triggered_by_session_id": triggered_by_session_id,
        "total_contributing_scores": total_contributing_scores,
    }
    new_ghost_history = models.GhostHistory(**record_to_be_added)
    db.add(new_ghost_history)
    db.commit()
    db.refresh(new_ghost_history)
    ghost_history_inserted_record = new_ghost_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_history_inserted_record": ghost_history_inserted_record},
    }
    return res


async def put_ghost_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGhostHistoryId,
):
    id: str = raw_data.id
    ghost_wpm: Union[int, float] = raw_data.ghost_wpm
    total_contributing_scores: Union[int, float] = raw_data.total_contributing_scores
    triggered_by_session_id: Union[int, float] = raw_data.triggered_by_session_id
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.GhostHistory)
    query = query.filter(and_(models.GhostHistory.id == id))
    ghost_history_edited_record = query.first()

    if ghost_history_edited_record:
        for key, value in {
            "id": id,
            "ghost_wpm": ghost_wpm,
            "recorded_at_dt": recorded_at_dt,
            "triggered_by_session_id": triggered_by_session_id,
            "total_contributing_scores": total_contributing_scores,
        }.items():
            setattr(ghost_history_edited_record, key, value)

        db.commit()

        db.refresh(ghost_history_edited_record)

        ghost_history_edited_record = (
            ghost_history_edited_record.to_dict()
            if hasattr(ghost_history_edited_record, "to_dict")
            else vars(ghost_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_history_edited_record": ghost_history_edited_record},
    }
    return res


async def delete_ghost_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GhostHistory)
    query = query.filter(and_(models.GhostHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ghost_history_deleted = record_to_delete.to_dict()
    else:
        ghost_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ghost_history_deleted": ghost_history_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """-OhevWuOQ0nS63hKgGcB7umvyKtOFiSPuNV2IyXAHDw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """-OhevWuOQ0nS63hKgGcB7umvyKtOFiSPuNV2IyXAHDw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
