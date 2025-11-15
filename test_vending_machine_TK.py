"""
TPRG2131 – Project 1 – Vending Machine Test File
Name: Tom Kalhous (100368990)
File: test_vending_machine_TK.py
Date: Nov 17/25

Description: This program uses pytest to test the functions of
vending_machine_TK.py.

Source: Chat GPT.
"""

# Imports these classes from vending_machine_TK.py
from vending_machine_TK import StateMachine, WaitingState, AddCoinsState, DeliverProductState, CountChangeState

# Loads Python's import handling library
import importlib

# Loads vending_machine_TK and stores it as mod in order to
# access PRODUCTS, COINS, StateMachines, etc.
mod = importlib.import_module("vending_machine_TK")  

def product_with_price(price_cents: int) -> str:
    """Return any product key that matches price_cents."""
    for name, price in mod.PRODUCTS.items():
        if price == price_cents:
            return name
    raise AssertionError(f"No product priced {price_cents}¢ in PRODUCTS: {mod.PRODUCTS}")

def test_VendingMachine():
    '''This test function checks to make sure that the vending machine
    is working properly (ie: starting up, adding coins, returning
    money, buying an item and getting change.'''
    
    # Checks if in waiting state
    vending = StateMachine()
    assert vending.state.name == 'waiting'
    
    # This test "puts" in a dime to ensure "add_coins" and
    # balance is working properly.
    vending.event = 'dime'      # 10 cents
    vending.update()
    assert vending.state.name == 'add_coins'
    assert vending.balance == 10  # cents

    # This test simulates a "RETURN" button to get money back
    vending.event = 'return'
    vending.update()
    assert vending.state.name == 'count_change'
    assert "10" in vending.message  # "Returned coins: 10¢"

    # This test finishes returning the change and go back to waiting
    vending.event = 'tick'
    vending.update()
    assert vending.state.name == 'waiting'
    assert vending.balance == 0

    # This test "pretends" to insert a toonie and shows poper balance
    vending.event = 'toonie'     
    vending.update()
    assert vending.balance == 200
    
    # This test "pretends" to buy this item and "dispense" it or
    # count the change
    vending.event = 'Pot - 125'  
    vending.update()             
    assert vending.state.name in ('deliver_product', 'count_change')
    
    # "Tick" allows machine to finsish sale
    vending.event = 'tick'
    vending.update()   # Moves to "count_change"
    
    # Tests to see if "75" appears in refund msg
    if vending.state.name == 'count_change':
        assert "75" in vending.message
        vending.event = 'tick'
        vending.update()
    assert vending.state.name == 'waiting'
    assert vending.balance == 0

def test_start_state_is_waiting():
    ''' Tests to see if machine is in waiting mode'''
    vm = StateMachine()
    assert vm.state.name == "waiting"

def test_first_coin_to_add_coins_and_accumulates():
    ''' Tests to ensure that coins add up correctly'''
    vm = StateMachine()
    vm.event = "dime"; vm.update()
    assert vm.state.name == "add_coins"
    assert vm.balance == 10
    vm.event = "quarter"; vm.update()
    assert vm.state.name == "add_coins"
    assert vm.balance == 35

def test_return_from_add_coins_refunds_all_then_waiting():
    ''' Tests what happens when user inserts coins but decides to
    press RETUN before buying anything '''
    vm = StateMachine()
    vm.event = "dime"; vm.update()
    vm.event = "quarter"; vm.update()       
    vm.event = "return"; vm.update()
    assert vm.state.name == "count_change"
    assert "35" in vm.message
    vm.event = "tick"; vm.update()
    assert vm.state.name == "waiting"
    assert vm.balance == 0
    assert vm.selected is None

def test_select_with_insufficient_funds_stays_in_add_coins():
    ''' This test ensures that program stays in "add_coins" when
    not enough coins have been added '''
    vm = StateMachine()
    item = product_with_price(125)
    vm.event = item; vm.update()           
    assert vm.state.name == "add_coins"
    vm.event = "nickel"; vm.update()
    vm.event = item; vm.update()
    assert vm.state.name == "add_coins"

def test_exact_pay_returns_to_waiting_no_change():
    ''' This test ensures that the user ends up back in "waiting" with
    zero balance and no selction after an "exact pay purchase" occurs '''
    vm = StateMachine()
    price = 150 if 150 in mod.PRODUCTS.values() else 125
    item = product_with_price(price)

    if price == 150:
        vm.event = "loonie"; vm.update()    
        vm.event = "quarter"; vm.update()   
        vm.event = "quarter"; vm.update()   
    else:
        vm.event = "loonie"; vm.update()    
        vm.event = "quarter"; vm.update()   

    vm.event = item; vm.update()            
    vm.event = "tick"; vm.update()          
    if vm.state.name == "count_change":
        vm.event = "tick"; vm.update()
    assert vm.state.name == "waiting"
    assert vm.balance == 0
    assert vm.selected is None

def test_overpay_returns_expected_change():
    ''' This test checks that if the user over paid, they will
    get back the correct change '''
    vm = StateMachine()
    item = product_with_price(125)
    vm.event = "toonie"; vm.update()        
    vm.event = item; vm.update()            
    vm.event = "tick"; vm.update()          
    assert vm.state.name == "count_change"
    assert "75" in vm.message
    vm.event = "tick"; vm.update()          
    assert vm.state.name == "waiting"
    assert vm.balance == 0

def test_invalid_event_is_ignored():
    ''' Test to ensure that machine doesn't crash or change states
    when it doesn't recognize a user input '''
    vm = StateMachine()
    before = vm.state.name
    vm.event = "__BOGUS__"; vm.update()
    assert vm.state.name == before

if __name__ == "__main__":
    import pytest, sys
    sys.exit(pytest.main(["-q", __file__]))
