import pytest
from app.services.image_matching import compare_images, compute_dhash
from app.services.real_search import RealSearchService, decode_bing_url
from PIL import Image

def test_image_matching_identical():
    img_url = "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400"
    score, details = compare_images(img_url, img_url)
    assert score >= 0.95
    assert "Direct visual match" in details

def test_dhash_calculation():
    im = Image.new("RGB", (64, 64), color="red")
    val = compute_dhash(im)
    assert isinstance(val, int)

def test_decode_bing_url():
    # Valid base64 wrapped url
    wrapped = "https://www.bing.com/ck/a?!&&p=abc&u=a1aHR0cHM6Ly9naXRodWIuY29tL3Rlc3Q"
    decoded = decode_bing_url(wrapped)
    assert "github.com/test" in decoded

@pytest.mark.asyncio
async def test_real_footprint_discovery():
    dataset = await RealSearchService.discover_real_footprint("Linus Torvalds")
    assert "candidates" in dataset
    assert len(dataset["candidates"]) >= 1
    cand = dataset["candidates"][0]
    assert "Linus" in cand["display_name"]
    assert len(cand["signals"]) == 7
    assert cand["net_score"] >= 0.80
    assert len(cand["profiles"]) >= 1
