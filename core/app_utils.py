import time
from datetime import datetime, timezone


def get_current_utc_time():
    # get the current utc time
    t = datetime.now(timezone.utc)
    # convert to unix, this will keep the utc timezone
    unix = t.timestamp()
    # convert back to datetime, specifying that the timestamp is in UTC
    t2 = datetime.fromtimestamp(unix, tz=timezone.utc)
    return t2


def get_current_utc_epoch():
    """returns the current unix epoch as int"""
    return int(time.time())


def strip_text_or_none(text: str):
    """strips text, returns None is only spaces"""
    if isinstance(text, str):
        text = " ".join([i.strip() for i in text.split() if i])
        text = text.strip()
        if len(text) > 0:
            return text
        else:
            return None
    return None


if __name__ == "__main__":
    pass
