import io

import pypdf

from app.cv_generator import build_cv
from app.job_search import _match_score, _profile_keywords
from app.matching import contains_keyword, split_keywords
from app.models import Profile


def _profile() -> Profile:
    return Profile.model_validate({
        'contact': {'full_name': 'Örnek Kişi', 'title': 'Kalfa', 'email': 'ornek@example.com'},
        'education': [{'school': 'Okul', 'degree': 'Lise', 'start_date': '2010'}],
        'skills': [{'category': 'Genel', 'items': ['İletişim', 'bakım']}],
        'languages': ['Türkçe'],
    })


def test_keywords_match_turkish_capitals():
    assert contains_keyword('İletişim becerileri güçlü', 'iletişim')
    assert contains_keyword('REÇETE KARŞILAMA VE BAKIM', 'bakım')
    assert contains_keyword('SQL Is Required', 'sql')
    assert not contains_keyword('bakımsız', 'bakım')
    assert split_keywords('İLETİŞİM') == split_keywords('iletişim')


def test_score_ignores_letter_case():
    keywords = _profile_keywords(_profile())
    assert len(keywords) == 2
    assert _match_score('İLETİŞİM ve BAKIM', keywords) == 1.0


def test_cv_section_titles_use_turkish_capitals():
    text = pypdf.PdfReader(io.BytesIO(bytes(build_cv(_profile()).output()))).pages[0].extract_text()
    assert 'EĞİTİM' in text
    assert 'DİLLER' in text
