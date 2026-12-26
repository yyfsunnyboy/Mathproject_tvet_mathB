import base64
from xml.etree import ElementTree as ET
from core import junior_kangxuan_1down_61_candidate as geometry
from core import junior_kangxuan_1down_51_candidate as stats


def test_unique_nested_geometry_captions():
    ns="{http://www.w3.org/2000/svg}"
    for n in (24,25):
        for seed in range(20):
            q=geometry.generate(n,seed)
            root=ET.fromstring(base64.b64decode(q["image_base64"].split(",",1)[1]))
            labels=["".join(el.itertext()) for el in root.iter(ns+"text")]
            assert labels.count("視圖(一)")==labels.count("視圖(二)")==1
    root=ET.fromstring(base64.b64decode(stats.generate(35,0)["image_base64"].split(",",1)[1]))
    assert ["".join(el.itertext()) for el in root.iter(ns+"text")].count("0")>=2
