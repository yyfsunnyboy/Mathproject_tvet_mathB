import pytest
from core.checkers.junior_ratio_proportion_checker import check_ratio
@pytest.mark.parametrize("got,expected,simplest,want",[
("7:2:7","7:2:7",True,True),("14:4:14","7:2:7",True,False),("14:4:14","7:2:7",False,True),
("3.5:1:3.5","7:2:7",False,True),("7：2：7","7:2:7",True,True),("7:2","7:2:7",True,False),
("7:2:8","7:2:7",True,False),("-7:-2:-7","7:2:7",True,False),
("1:2","1:2",True,True),("2:4","1:2",True,False),("0:3","0:1",False,True),
("1:0","1:0",True,False),("1:2:3:4","1:2:3",False,False)])
def test_ratio(got,expected,simplest,want): assert check_ratio(got,expected,simplest) is want
