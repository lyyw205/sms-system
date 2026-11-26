"""네이버 개인정보 마스킹(2026-11-26~) — 가려진 값이 원본을 덮어쓰면 안 된다."""
from app.db.models import Reservation, ReservationStatus
from app.services.naver_sync import _update_reservation


def _existing(db, *, name="김민용", phone="01012347531"):
    res = Reservation(
        tenant_id=1, customer_name=name, phone=phone,
        check_in_date="2026-12-24", check_in_time="15:00",
        check_out_date="2026-12-25", status=ReservationStatus.CONFIRMED,
        booking_source="naver", naver_booking_id="1418345787",
        booking_count=1, party_size=1,
    )
    db.add(res)
    db.commit()
    return res


def _payload(**over):
    base = {
        "status": "confirmed",
        "customer_name": "김*용", "phone": "***-****-7531",
        "date": "2026-12-24", "time": "15:00", "end_date": "2026-12-25",
        "booking_count": 1, "people_count": 1,
        "_is_dormitory": True, "_has_room_link": False,
    }
    base.update(over)
    return base


def test_masked_values_do_not_overwrite_real_contact(db):
    res = _existing(db)
    _update_reservation(db, res, _payload())
    db.commit()
    db.refresh(res)
    assert res.customer_name == "김민용"
    assert res.phone == "01012347531"


def test_unmasked_values_still_update(db):
    res = _existing(db)
    _update_reservation(db, res, _payload(customer_name="김민영", phone="01099990000"))
    db.commit()
    db.refresh(res)
    assert res.customer_name == "김민영"
    assert res.phone == "01099990000"


def test_unmasked_value_replaces_masked_one(db):
    res = _existing(db, name="김*용", phone="***-****-7531")
    _update_reservation(db, res, _payload(customer_name="김민용", phone="01012347531"))
    db.commit()
    db.refresh(res)
    assert res.customer_name == "김민용"
    assert res.phone == "01012347531"
