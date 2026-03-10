from src.data.realtime_feed import RealtimeDataFeed


def test_realtime_feed_connect_publish_and_subscribe():
    feed = RealtimeDataFeed(provider_name="sim_provider", symbols=["QQQ", "NQ", "AAPL"])
    collected = []
    feed.subscribe(collected.append)

    feed.connect()
    event = feed.publish_tick(timestamp="2026-01-01T09:30:00Z", symbol="QQQ", price=500.25)

    assert feed.is_connected is True
    assert event.symbol == "QQQ"
    assert len(collected) == 1


def test_realtime_feed_requires_connection():
    feed = RealtimeDataFeed(provider_name="sim_provider", symbols=["QQQ"])
    try:
        feed.publish_tick(timestamp="t", symbol="QQQ", price=1.0)
        raise AssertionError("Expected RuntimeError")
    except RuntimeError:
        pass
