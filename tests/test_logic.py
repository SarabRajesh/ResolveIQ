import pytest
from logic import priority, validate_ticket, TRANSITIONS
from classifier import train_model, load_data

@pytest.mark.parametrize('impact,urgency,expected', [(1,1,'Low'),(1,3,'Medium'),(2,3,'High'),(3,3,'Critical')])
def test_priority(impact,urgency,expected):
    assert priority(impact,urgency) == expected

def test_invalid_priority():
    with pytest.raises(ValueError):
        priority(0,3)

def test_invalid_ticket():
    with pytest.raises(ValueError):
        validate_ticket('','short')

def test_valid_ticket():
    validate_ticket('Demo employee','Cannot connect to VPN')

def test_transition():
    assert 'Resolved' not in TRANSITIONS['Open']

def test_model():
    texts, labels = load_data()
    assert len(texts) == len(labels) == 64
    assert train_model().predict(['VPN connection fails every morning'])[0] == 'Network'
