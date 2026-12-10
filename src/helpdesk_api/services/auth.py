from helpdesk_api.core.exceptions import (
    DuplicateEntityError,
    InactiveUserError,
    InvalidCredentialsError,
)
from helpdesk_api.core.security import create_access_token, hash_password, verify_password
from helpdesk_api.models.user import User
from helpdesk_api.repositories.user import UserRepositoryProtocol
from helpdesk_api.schemas.auth import TokenResponse, UserCreate, UserResponse


class AuthService:
    """Application service handling authentication and user registration."""

    def __init__(self, repository: UserRepositoryProtocol) -> None:
        self._repository = repository

    def authenticate(self, email: str, password: str) -> TokenResponse:
        """Validate user credentials and issue a signed JWT access token."""
        user = self._repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError
        if not user.is_active:
            raise InactiveUserError

        token = create_access_token(subject=str(user.id), role=user.role.value)
        return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

    def register_user(self, payload: UserCreate) -> User:
        """Register a new operator account after verifying email uniqueness."""
        if self._repository.get_by_email(payload.email) is not None:
            raise DuplicateEntityError("User", "email", payload.email)

        user = User(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=payload.role,
        )
        return self._repository.save(user)

    def get_active_user(self, user_id: int) -> User:
        """Fetch an active user by ID or raise AuthenticationError."""
        user = self._repository.get_by_id(user_id)
        if user is None or not user.is_active:
            raise InactiveUserError
        return user

    def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> User:
        """Verify current password, update hash, and clear temporary password flag."""
        if not verify_password(current_password, user.hashed_password):
            raise InvalidCredentialsError
        user.hashed_password = hash_password(new_password)
        user.must_change_password = False
        return self._repository.save(user)
