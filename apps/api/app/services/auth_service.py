from datetime import UTC, datetime, timedelta

from app.schemas.auth import AuthMeResponse, AuthProvider, AuthRole, AuthSession, AuthUser


class AuthService:
    def get_current_session(self) -> AuthMeResponse:
        now = datetime.now(tz=UTC)

        session = AuthSession(
            provider=AuthProvider.MOCK_FIREBASE,
            issued_at=now,
            expires_at=now + timedelta(hours=12),
            user=AuthUser(
                uid="user_analyst_001",
                email="analyst@alphaextract.ai",
                display_name="Jordan Analyst",
                role=AuthRole.ANALYST,
            ),
        )

        return AuthMeResponse(session=session)
