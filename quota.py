"""Photos read per day (the reading service is paid / limited): so many per phone, and so many for the whole app.
Kept in the memory of the server: after a restart the count starts again, never the other way round."""
import datetime
import threading

import streamlit as st

PER_PHONE, PER_APP = 10, 300       # changed without touching the code: IMAGES_PER_PHONE, IMAGES_PER_DAY in the Streamlit secrets


class Counter:
    def __init__(self):
        self.lock, self.day, self.used, self.total = threading.Lock(), None, {}, 0

    def _today(self):
        d = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date()      # Algeria
        if d != self.day:
            self.day, self.used, self.total = d, {}, 0

    def left(self, who, per_phone, per_app):
        with self.lock:
            self._today()
            return max(0, min(per_phone - self.used.get(who, 0), per_app - self.total))

    def take(self, who, per_phone, per_app):
        """one photo: False when there is none left (counted before reading: two taps at once cannot pass the limit)"""
        with self.lock:
            self._today()
            if self.used.get(who, 0) >= per_phone or self.total >= per_app:
                return False
            self.used[who] = self.used.get(who, 0) + 1
            self.total += 1
            return True

    def give_back(self, who):
        """the service did not answer: the pupil does not pay for it"""
        with self.lock:
            if self.used.get(who, 0) > 0:
                self.used[who] -= 1
                self.total = max(0, self.total - 1)


@st.cache_resource(show_spinner=False)
def counter():
    return Counter()


def _limit(name, default):
    try:
        return int(st.secrets[name])
    except Exception:
        return default


def limits():
    return _limit("IMAGES_PER_PHONE", PER_PHONE), _limit("IMAGES_PER_DAY", PER_APP)
