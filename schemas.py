from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AccountUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAccountUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomCartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    cart_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEcomCartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    cart_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_total_amount: float
    order_status: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    shipping_address_json: Optional[str]=None
    tracking_info_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEcomOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_total_amount: float
    order_status: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    shipping_address_json: Optional[str]=None
    tracking_info_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEcomProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomProducts(BaseModel):
    product_name: str
    product_description: Optional[str]=None
    product_price: float
    discount_percentage: Optional[Union[int, float]]=None
    category_name: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEcomProducts(BaseModel):
    product_name: str
    product_description: Optional[str]=None
    product_price: float
    discount_percentage: Optional[Union[int, float]]=None
    category_name: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    review_rating: int
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEcomReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    review_rating: int
    review_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcomWishlists(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEcomWishlists(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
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




class PostEcomReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    review_rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    review_rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcomProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=500)
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=500)
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcomWishlists(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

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



class PostEcomOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_total_amount: Any = Field(...)
    order_status: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    shipping_address_json: Optional[str]=None
    tracking_info_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    order_total_amount: Any = Field(...)
    order_status: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    shipping_address_json: Optional[str]=None
    tracking_info_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcomCartItems(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    cart_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    cart_quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcomProducts(BaseModel):
    product_name: str = Field(..., max_length=255)
    product_description: Optional[str]=None
    product_price: Any = Field(...)
    discount_percentage: Optional[Union[int, float]]=None
    category_name: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcomProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_name: str = Field(..., max_length=255)
    product_description: Optional[str]=None
    product_price: Any = Field(...)
    discount_percentage: Optional[Union[int, float]]=None
    category_name: Optional[str]=None
    stock_quantity: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAccountUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAccountUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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

class GetEcomReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcomProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcomWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcomOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcomCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcomProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_ecom_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAccountUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_account_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAccountUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_account_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcomWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ecom_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
