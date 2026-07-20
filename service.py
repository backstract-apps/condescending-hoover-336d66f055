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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_ecom_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomReviews)

    ecom_reviews_all = query.all()
    ecom_reviews_all = (
        [new_data.to_dict() for new_data in ecom_reviews_all]
        if ecom_reviews_all
        else ecom_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_reviews_all": ecom_reviews_all},
    }
    return res


async def get_ecom_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomReviews)
    query = query.filter(and_(models.EcomReviews.id == id))

    ecom_reviews_one = query.first()

    ecom_reviews_one = (
        (
            ecom_reviews_one.to_dict()
            if hasattr(ecom_reviews_one, "to_dict")
            else vars(ecom_reviews_one)
        )
        if ecom_reviews_one
        else ecom_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_reviews_one": ecom_reviews_one},
    }
    return res


async def post_ecom_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    review_rating: Union[int, float] = raw_data.review_rating
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "review_text": review_text,
        "created_at_dt": created_at_dt,
        "review_rating": review_rating,
        "updated_at_dt": updated_at_dt,
    }
    new_ecom_reviews = models.EcomReviews(**record_to_be_added)
    db.add(new_ecom_reviews)
    db.commit()
    db.refresh(new_ecom_reviews)
    ecom_reviews_inserted_record = new_ecom_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_reviews_inserted_record": ecom_reviews_inserted_record},
    }
    return res


async def put_ecom_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    review_rating: Union[int, float] = raw_data.review_rating
    review_text: str = raw_data.review_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EcomReviews)
    query = query.filter(and_(models.EcomReviews.id == id))
    ecom_reviews_edited_record = query.first()

    if ecom_reviews_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "review_text": review_text,
            "created_at_dt": created_at_dt,
            "review_rating": review_rating,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(ecom_reviews_edited_record, key, value)

        db.commit()

        db.refresh(ecom_reviews_edited_record)

        ecom_reviews_edited_record = (
            ecom_reviews_edited_record.to_dict()
            if hasattr(ecom_reviews_edited_record, "to_dict")
            else vars(ecom_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_reviews_edited_record": ecom_reviews_edited_record},
    }
    return res


async def delete_ecom_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomReviews)
    query = query.filter(and_(models.EcomReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_reviews_deleted = record_to_delete.to_dict()
    else:
        ecom_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_reviews_deleted": ecom_reviews_deleted},
    }
    return res


async def get_ecom_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomProductImages)

    ecom_product_images_all = query.all()
    ecom_product_images_all = (
        [new_data.to_dict() for new_data in ecom_product_images_all]
        if ecom_product_images_all
        else ecom_product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_product_images_all": ecom_product_images_all},
    }
    return res


async def get_ecom_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomProductImages)
    query = query.filter(and_(models.EcomProductImages.id == id))

    ecom_product_images_one = query.first()

    ecom_product_images_one = (
        (
            ecom_product_images_one.to_dict()
            if hasattr(ecom_product_images_one, "to_dict")
            else vars(ecom_product_images_one)
        )
        if ecom_product_images_one
        else ecom_product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_product_images_one": ecom_product_images_one},
    }
    return res


async def post_ecom_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "is_primary": is_primary,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_ecom_product_images = models.EcomProductImages(**record_to_be_added)
    db.add(new_ecom_product_images)
    db.commit()
    db.refresh(new_ecom_product_images)
    ecom_product_images_inserted_record = new_ecom_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ecom_product_images_inserted_record": ecom_product_images_inserted_record
        },
    }
    return res


async def put_ecom_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EcomProductImages)
    query = query.filter(and_(models.EcomProductImages.id == id))
    ecom_product_images_edited_record = query.first()

    if ecom_product_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "is_primary": is_primary,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(ecom_product_images_edited_record, key, value)

        db.commit()

        db.refresh(ecom_product_images_edited_record)

        ecom_product_images_edited_record = (
            ecom_product_images_edited_record.to_dict()
            if hasattr(ecom_product_images_edited_record, "to_dict")
            else vars(ecom_product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ecom_product_images_edited_record": ecom_product_images_edited_record
        },
    }
    return res


async def delete_ecom_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomProductImages)
    query = query.filter(and_(models.EcomProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_product_images_deleted = record_to_delete.to_dict()
    else:
        ecom_product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_product_images_deleted": ecom_product_images_deleted},
    }
    return res


async def get_ecom_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomWishlists)

    ecom_wishlists_all = query.all()
    ecom_wishlists_all = (
        [new_data.to_dict() for new_data in ecom_wishlists_all]
        if ecom_wishlists_all
        else ecom_wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_wishlists_all": ecom_wishlists_all},
    }
    return res


async def get_ecom_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomWishlists)
    query = query.filter(and_(models.EcomWishlists.id == id))

    ecom_wishlists_one = query.first()

    ecom_wishlists_one = (
        (
            ecom_wishlists_one.to_dict()
            if hasattr(ecom_wishlists_one, "to_dict")
            else vars(ecom_wishlists_one)
        )
        if ecom_wishlists_one
        else ecom_wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_wishlists_one": ecom_wishlists_one},
    }
    return res


async def post_ecom_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_ecom_wishlists = models.EcomWishlists(**record_to_be_added)
    db.add(new_ecom_wishlists)
    db.commit()
    db.refresh(new_ecom_wishlists)
    ecom_wishlists_inserted_record = new_ecom_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_wishlists_inserted_record": ecom_wishlists_inserted_record},
    }
    return res


async def put_ecom_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EcomWishlists)
    query = query.filter(and_(models.EcomWishlists.id == id))
    ecom_wishlists_edited_record = query.first()

    if ecom_wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(ecom_wishlists_edited_record, key, value)

        db.commit()

        db.refresh(ecom_wishlists_edited_record)

        ecom_wishlists_edited_record = (
            ecom_wishlists_edited_record.to_dict()
            if hasattr(ecom_wishlists_edited_record, "to_dict")
            else vars(ecom_wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_wishlists_edited_record": ecom_wishlists_edited_record},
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


async def get_ecom_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomOrders)

    ecom_orders_all = query.all()
    ecom_orders_all = (
        [new_data.to_dict() for new_data in ecom_orders_all]
        if ecom_orders_all
        else ecom_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_orders_all": ecom_orders_all},
    }
    return res


async def get_ecom_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomOrders)
    query = query.filter(and_(models.EcomOrders.id == id))

    ecom_orders_one = query.first()

    ecom_orders_one = (
        (
            ecom_orders_one.to_dict()
            if hasattr(ecom_orders_one, "to_dict")
            else vars(ecom_orders_one)
        )
        if ecom_orders_one
        else ecom_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_orders_one": ecom_orders_one},
    }
    return res


async def post_ecom_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    order_total_amount: float = raw_data.order_total_amount
    order_status: str = raw_data.order_status
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    shipping_address_json: str = raw_data.shipping_address_json
    tracking_info_json: str = raw_data.tracking_info_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "order_status": order_status,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "order_total_amount": order_total_amount,
        "tracking_info_json": tracking_info_json,
        "shipping_address_json": shipping_address_json,
    }
    new_ecom_orders = models.EcomOrders(**record_to_be_added)
    db.add(new_ecom_orders)
    db.commit()
    db.refresh(new_ecom_orders)
    ecom_orders_inserted_record = new_ecom_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_orders_inserted_record": ecom_orders_inserted_record},
    }
    return res


async def put_ecom_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    order_total_amount: float = raw_data.order_total_amount
    order_status: str = raw_data.order_status
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    shipping_address_json: str = raw_data.shipping_address_json
    tracking_info_json: str = raw_data.tracking_info_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EcomOrders)
    query = query.filter(and_(models.EcomOrders.id == id))
    ecom_orders_edited_record = query.first()

    if ecom_orders_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "order_status": order_status,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "order_total_amount": order_total_amount,
            "tracking_info_json": tracking_info_json,
            "shipping_address_json": shipping_address_json,
        }.items():
            setattr(ecom_orders_edited_record, key, value)

        db.commit()

        db.refresh(ecom_orders_edited_record)

        ecom_orders_edited_record = (
            ecom_orders_edited_record.to_dict()
            if hasattr(ecom_orders_edited_record, "to_dict")
            else vars(ecom_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_orders_edited_record": ecom_orders_edited_record},
    }
    return res


async def delete_ecom_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomOrders)
    query = query.filter(and_(models.EcomOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_orders_deleted = record_to_delete.to_dict()
    else:
        ecom_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_orders_deleted": ecom_orders_deleted},
    }
    return res


async def get_ecom_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomCartItems)

    ecom_cart_items_all = query.all()
    ecom_cart_items_all = (
        [new_data.to_dict() for new_data in ecom_cart_items_all]
        if ecom_cart_items_all
        else ecom_cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_cart_items_all": ecom_cart_items_all},
    }
    return res


async def get_ecom_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomCartItems)
    query = query.filter(and_(models.EcomCartItems.id == id))

    ecom_cart_items_one = query.first()

    ecom_cart_items_one = (
        (
            ecom_cart_items_one.to_dict()
            if hasattr(ecom_cart_items_one, "to_dict")
            else vars(ecom_cart_items_one)
        )
        if ecom_cart_items_one
        else ecom_cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_cart_items_one": ecom_cart_items_one},
    }
    return res


async def post_ecom_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomCartItems,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    cart_quantity: Union[int, float] = raw_data.cart_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "cart_quantity": cart_quantity,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_ecom_cart_items = models.EcomCartItems(**record_to_be_added)
    db.add(new_ecom_cart_items)
    db.commit()
    db.refresh(new_ecom_cart_items)
    ecom_cart_items_inserted_record = new_ecom_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_cart_items_inserted_record": ecom_cart_items_inserted_record},
    }
    return res


async def put_ecom_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomCartItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    cart_quantity: Union[int, float] = raw_data.cart_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EcomCartItems)
    query = query.filter(and_(models.EcomCartItems.id == id))
    ecom_cart_items_edited_record = query.first()

    if ecom_cart_items_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "cart_quantity": cart_quantity,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(ecom_cart_items_edited_record, key, value)

        db.commit()

        db.refresh(ecom_cart_items_edited_record)

        ecom_cart_items_edited_record = (
            ecom_cart_items_edited_record.to_dict()
            if hasattr(ecom_cart_items_edited_record, "to_dict")
            else vars(ecom_cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_cart_items_edited_record": ecom_cart_items_edited_record},
    }
    return res


async def delete_ecom_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomCartItems)
    query = query.filter(and_(models.EcomCartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_cart_items_deleted = record_to_delete.to_dict()
    else:
        ecom_cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_cart_items_deleted": ecom_cart_items_deleted},
    }
    return res


async def get_ecom_products(
    request: Request,
    db: Session,
):

    query = db.query(models.EcomProducts)

    ecom_products_all = query.all()
    ecom_products_all = (
        [new_data.to_dict() for new_data in ecom_products_all]
        if ecom_products_all
        else ecom_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_products_all": ecom_products_all},
    }
    return res


async def get_ecom_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomProducts)
    query = query.filter(and_(models.EcomProducts.id == id))

    ecom_products_one = query.first()

    ecom_products_one = (
        (
            ecom_products_one.to_dict()
            if hasattr(ecom_products_one, "to_dict")
            else vars(ecom_products_one)
        )
        if ecom_products_one
        else ecom_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_products_one": ecom_products_one},
    }
    return res


async def post_ecom_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcomProducts,
):
    product_name: str = raw_data.product_name
    product_description: str = raw_data.product_description
    product_price: float = raw_data.product_price
    discount_percentage: Union[int, float] = raw_data.discount_percentage
    category_name: str = raw_data.category_name
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    average_rating: float = raw_data.average_rating
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "product_name": product_name,
        "category_name": category_name,
        "created_at_dt": created_at_dt,
        "product_price": product_price,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "stock_quantity": stock_quantity,
        "discount_percentage": discount_percentage,
        "product_description": product_description,
    }
    new_ecom_products = models.EcomProducts(**record_to_be_added)
    db.add(new_ecom_products)
    db.commit()
    db.refresh(new_ecom_products)
    ecom_products_inserted_record = new_ecom_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_products_inserted_record": ecom_products_inserted_record},
    }
    return res


async def put_ecom_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcomProductsId,
):
    id: str = raw_data.id
    product_name: str = raw_data.product_name
    product_description: str = raw_data.product_description
    product_price: float = raw_data.product_price
    discount_percentage: Union[int, float] = raw_data.discount_percentage
    category_name: str = raw_data.category_name
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    average_rating: float = raw_data.average_rating
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EcomProducts)
    query = query.filter(and_(models.EcomProducts.id == id))
    ecom_products_edited_record = query.first()

    if ecom_products_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "product_name": product_name,
            "category_name": category_name,
            "created_at_dt": created_at_dt,
            "product_price": product_price,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "stock_quantity": stock_quantity,
            "discount_percentage": discount_percentage,
            "product_description": product_description,
        }.items():
            setattr(ecom_products_edited_record, key, value)

        db.commit()

        db.refresh(ecom_products_edited_record)

        ecom_products_edited_record = (
            ecom_products_edited_record.to_dict()
            if hasattr(ecom_products_edited_record, "to_dict")
            else vars(ecom_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_products_edited_record": ecom_products_edited_record},
    }
    return res


async def get_account_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.AccountUserProfiles)

    account_user_profiles_all = query.all()
    account_user_profiles_all = (
        [new_data.to_dict() for new_data in account_user_profiles_all]
        if account_user_profiles_all
        else account_user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_user_profiles_all": account_user_profiles_all},
    }
    return res


async def get_account_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccountUserProfiles)
    query = query.filter(and_(models.AccountUserProfiles.id == id))

    account_user_profiles_one = query.first()

    account_user_profiles_one = (
        (
            account_user_profiles_one.to_dict()
            if hasattr(account_user_profiles_one, "to_dict")
            else vars(account_user_profiles_one)
        )
        if account_user_profiles_one
        else account_user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_user_profiles_one": account_user_profiles_one},
    }
    return res


async def post_account_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostAccountUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_account_user_profiles = models.AccountUserProfiles(**record_to_be_added)
    db.add(new_account_user_profiles)
    db.commit()
    db.refresh(new_account_user_profiles)
    account_user_profiles_inserted_record = new_account_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "account_user_profiles_inserted_record": account_user_profiles_inserted_record
        },
    }
    return res


async def put_account_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAccountUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AccountUserProfiles)
    query = query.filter(and_(models.AccountUserProfiles.id == id))
    account_user_profiles_edited_record = query.first()

    if account_user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(account_user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(account_user_profiles_edited_record)

        account_user_profiles_edited_record = (
            account_user_profiles_edited_record.to_dict()
            if hasattr(account_user_profiles_edited_record, "to_dict")
            else vars(account_user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "account_user_profiles_edited_record": account_user_profiles_edited_record
        },
    }
    return res


async def delete_ecom_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomProducts)
    query = query.filter(and_(models.EcomProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_products_deleted = record_to_delete.to_dict()
    else:
        ecom_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_products_deleted": ecom_products_deleted},
    }
    return res


async def delete_account_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AccountUserProfiles)
    query = query.filter(and_(models.AccountUserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        account_user_profiles_deleted = record_to_delete.to_dict()
    else:
        account_user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"account_user_profiles_deleted": account_user_profiles_deleted},
    }
    return res


async def delete_ecom_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcomWishlists)
    query = query.filter(and_(models.EcomWishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ecom_wishlists_deleted = record_to_delete.to_dict()
    else:
        ecom_wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ecom_wishlists_deleted": ecom_wishlists_deleted},
    }
    return res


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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwcm90b3R5cGUyQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICI1ZmVkMWRiYTcwZGU0YTA1OTViZTczM2Y0N2JlY2MxYiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI1ZmVkMWRiYTcwZGU0YTA1OTViZTczM2Y0N2JlY2MxYiIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NTEzNjYzNiwgImV4cGlyeV90aW1lIjogMTc4NTEzNjYzNn36yYJANONvcFqM3rs6NyVRuDODgyh_IaTqukk62jU38DTVbDuw4lH7vkztXSDyKC4rUBWolAFR5I8c7_Fj8QYG",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_d4f8233c05cf45c3adc96c443dca24ae",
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

    secret_key = """WzkunLnKzYA4M9Kg3AdHCkNH3nxm2-pvEMw-jqaUklA="""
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

    secret_key = """WzkunLnKzYA4M9Kg3AdHCkNH3nxm2-pvEMw-jqaUklA="""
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
            """WzkunLnKzYA4M9Kg3AdHCkNH3nxm2-pvEMw-jqaUklA=""",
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
