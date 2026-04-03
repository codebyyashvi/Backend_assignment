import os
import sys
from pathlib import Path
import pytest
import pytest_asyncio
from dotenv import load_dotenv

# Add parent directory to path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import app

# Load test environment variables
load_dotenv()

@pytest.fixture
def admin_token():
    """Mock admin JWT token for testing."""
    from utils.auth import create_access_token
    return create_access_token(subject="admin_user_id")

@pytest.fixture
def viewer_token():
    """Mock viewer JWT token for testing."""
    from utils.auth import create_access_token
    return create_access_token(subject="viewer_user_id")

@pytest.fixture
def analyst_token():
    """Mock analyst JWT token for testing."""
    from utils.auth import create_access_token
    return create_access_token(subject="analyst_user_id")
