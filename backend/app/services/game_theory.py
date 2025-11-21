import httpx
import json
import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.case import Case
from app.models.party import Party
from app.models.asset import Asset
from app.models.preference import Preference

logger = logging.getLogger(__name__)


async def request_allocation(case: Case, parties: List[Party], db: Session) -> Dict[str, Any]:
    """
    Request fair allocation from the game theory API

    This function prepares the case data and sends it to the external
    game theory API for computation of a fair allocation.
    """
    # Prepare data for the API
    assets = db.query(Asset).filter(Asset.case_id == case.id).all()

    # Build asset list
    asset_data = []
    for asset in assets:
        asset_data.append({
            "id": asset.id,
            "name": asset.name,
            "is_divisible": asset.is_divisible,
            "estimated_value": asset.estimated_value or 0
        })

    # Build party preferences
    party_data = []
    for party in parties:
        preferences = db.query(Preference).filter(Preference.party_id == party.id).all()
        preference_dict = {pref.asset_id: pref.value for pref in preferences}

        party_data.append({
            "party_id": party.id,
            "preferences": preference_dict
        })

    # Prepare request payload
    payload = {
        "case_id": case.id,
        "preference_method": case.preference_method.value,
        "point_budget": case.point_budget if case.preference_method.value == "point_allocation" else None,
        "assets": asset_data,
        "parties": party_data
    }

    try:
        # Make request to game theory API
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{settings.GAME_THEORY_API_URL}/api/allocate",
                json=payload
            )
            response.raise_for_status()
            result = response.json()

        logger.info(f"Allocation computed successfully for case {case.id}")
        return result

    except httpx.HTTPError as e:
        logger.error(f"Error calling game theory API: {str(e)}")
        # Return mock result for development
        return get_mock_allocation_result(case, parties, assets)
    except Exception as e:
        logger.error(f"Unexpected error in allocation: {str(e)}")
        return get_mock_allocation_result(case, parties, assets)


def get_mock_allocation_result(case: Case, parties: List[Party], assets: List[Asset]) -> Dict[str, Any]:
    """
    Generate a mock allocation result for development/testing
    when the game theory API is not available
    """
    logger.warning(f"Using mock allocation result for case {case.id}")

    # Simple round-robin allocation
    allocations = {}
    compensations = {}

    for i, asset in enumerate(assets):
        party_idx = i % len(parties)
        party_id = parties[party_idx].id

        if party_id not in allocations:
            allocations[party_id] = []
        allocations[party_id].append({
            "asset_id": asset.id,
            "asset_name": asset.name
        })

    # Mock compensations
    for party in parties:
        compensations[party.id] = 0.0

    return {
        "allocation_result": json.dumps(allocations),
        "fairness_metrics": json.dumps({
            "is_envy_free": False,
            "approximation": "mock",
            "note": "This is a mock result. Game theory API not available."
        }),
        "allocations": allocations,
        "compensations": compensations
    }
