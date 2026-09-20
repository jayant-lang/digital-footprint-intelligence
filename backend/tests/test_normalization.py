from app.services.normalization import (
    jaro_winkler_similarity,
    levenshtein_distance,
    normalize_domain,
    normalize_name,
    normalize_organization,
    normalize_username,
)

def test_normalize_name():
    assert normalize_name("Dr. Alexander Vance, PhD") == "alexander vance"
    assert normalize_name("Alex Vance, CISSP") == "alex vance"
    assert normalize_name("John A. Doe") == "john doe"
    assert normalize_name("  Jane   Smith  ") == "jane smith"

def test_normalize_username():
    assert normalize_username("@alex_vance") == "alexvance"
    assert normalize_username("john.doe-99") == "johndoe99"
    assert normalize_username("avance-sec") == "avancesec"

def test_normalize_domain():
    assert normalize_domain("https://www.vance.security/blog/") == "vance.security"
    assert normalize_domain("http://CYBERSHIELD.IO") == "cybershield.io"
    assert normalize_domain("github.com/alexvance") == "github.com"

def test_normalize_organization():
    assert normalize_organization("CyberShield Security, Inc.") == "cybershield"
    assert normalize_organization("Acme Corp.") == "acme"
    assert normalize_organization("Sentinel Technologies LLC") == "sentinel"

def test_string_similarity_metrics():
    assert jaro_winkler_similarity("alexvance", "alexvance") == 1.0
    sim = jaro_winkler_similarity("alexvance", "avance-sec")
    assert sim > 0.60
    assert levenshtein_distance("kitten", "sitting") == 3
