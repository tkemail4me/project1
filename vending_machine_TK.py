"""
TPRG2131 – Project 1 – Vending Machine
Name: Tom Kalhous (100368990)
File: vending_machine_TK.py
Date: Nov 17/25

Description: This program uses a vending machine GUI where the user
can add coins and purchase items. If there is change, the correct
amount of change will be returned. Also, a Servo motor is activated
when an item is purchased to simulate a vending machine dispensing
a product. Finally, there is a push button to simulate a "Return Change"
button on a vending machine.

Source: Chat GPT and Copilot.
"""

# GUI import (FreeSimpleGUI)
import FreeSimpleGUI as sg  
from time import sleep

# Sets up Pi, Button and Servo when run on Pi
_PI = False
key1 = None
servo = None

try:
    from gpiozero import Button, Servo
    _PI = True
    key1 = Button(5)  # physical RETURN
    # Sets up servo pin and settings
    servo = Servo(17, min_pulse_width=0.0005, max_pulse_width=0.0025, initial_value=None)
except Exception:
    # Not on a Pi (or gpiozero missing) — GUI still works.
    pass


# List of coins and products
COINS = {"Nickel": 5, "Dime": 10, "Quarter": 25, "Loonie": 100, "Toonie": 200}
PRODUCTS = {
    "Pot - 125¢": 125,
    "Ecstasy - 150¢": 150,
    "Crack - 175¢": 175,
    "Meth - 200¢": 200,
    "LSD - 250¢": 250,
}

# 
class State:
    # Base class state for all states
    name = "State"
    def on_entry(self, m): pass
    def on_exit(self, m): pass
    def on_event(self, event, m): return self

class StateMachine:
    '''Keeps track of state, balance (¢), selected item, and messages.'''
    def __init__(self):
        self.event = ""  # Stores the latest button/event
        self.state = WaitingState()  # Starting state
        self.balance = 0  # Money in cents
        self.selected = None  # Product selected (if any)
        self.message = "Welcome"  # Msg shown to user

    def set_state(self, new_state):
        '''Switch to a new state safely.'''
        if new_state is self.state:
            return
        self.state.on_exit(self)
        self.state = new_state
        self.state.on_entry(self)

    def update(self):
        '''Handle the event stored in self.event.'''
        self.set_state(self.state.on_event(self.event, self))

    def add_coin(self, coin_key):
        '''Add value of coin to balance.'''
        self.balance += COINS[coin_key.capitalize()]
        self.message = f"+{COINS[coin_key.capitalize()]}¢  →  balance {self.balance}¢"

    def choose(self, item_name):
        '''Records which item user selected.'''
        self.selected = item_name
        self.message = f"Selected: {item_name} ({PRODUCTS[item_name]}¢)"

    def can_afford(self):
        '''Checks if there is enough balance to afford item.'''
        return self.selected in PRODUCTS and self.balance >= PRODUCTS[self.selected]

    def finish_sale_and_get_change(self):
        '''Calculates change after purchase and resets balance'''
        price = PRODUCTS[self.selected]
        change = max(self.balance - price, 0)
        self.balance = 0
        return change

    def cancel_and_return_all(self):
        '''Returns any change when user hits RETURN before buying.'''
        change = self.balance
        self.balance = 0
        self.selected = None
        return change

    def button_action(self):
        '''Physical RETURN button handler (GPIO 5 on the Pi).'''
        self.event = "return"
        self.update()
    
class WaitingState(State):
    '''Initial idle state. Waiting for coins or selection'''
    name = "waiting"
    
    def on_entry(self, m):
        m.message = "Insert coins or select an item."
        
    def on_event(self, e, m):
        '''Insert coin(s)'''
        if e.capitalize() in COINS:
            m.add_coin(e)
            return AddCoinsState()
        
        # Select and checks if enough money has been inserted into machine
        if e in PRODUCTS:
            m.choose(e)
            return DeliverProductState() if m.can_afford() else AddCoinsState()
        
        # If RETURN is pressed before coins inserted
        if e == "return":
            m.message = "No coins to return."
            return self
        return self

class AddCoinsState(State):
    '''Allows user to add coins, select item or press RETURN'''
    name = "add_coins"
    
    def on_event(self, e, m):
        '''Option to add more coins.'''
        if e.capitalize() in COINS:
            m.add_coin(e)
            return self
        
        # User can choose an item
        if e in PRODUCTS:
            m.choose(e)
            return DeliverProductState() if m.can_afford() else self
        
        # Refund balance
        if e == "return":
            return CountChangeState()
        return self

class DeliverProductState(State):
    '''Item is being dispensed'''
    name = "deliver_product"
    
    def on_entry(self, m):
        '''Dispensing function'''
        m.message = f"Dispensing {m.selected}…"
        
        # Activates servo motor to simulate product being dispensed
        if _PI and servo is not None:
            from time import sleep
            try:
                servo.mid()  # Moves servo motor to mid-point
                sleep(0.3)
                
                # Moves servo motor to 3 different positions
                for _ in range(2):
                    servo.min()
                    sleep(0.4)
                    servo.mid
                    sleep(0.4)
                    servo.max()
                    sleep(0.4)
                servo.value = None  # Turns off servo to avoid jitters
                
            # Prevents GUI from crashing if there is an issue with the servo.
            except Exception:
                pass
        
    def on_event(self, e, m):
        # Any event will finish dispensing and move forward
        change = m.finish_sale_and_get_change()
        
        # If overpaid, returns balance
        if change > 0:
            m.message = f"Returned change: {change}¢"
            return CountChangeState()
        
        # If exact payment, goes back to waiting for next action.
        m.selected = None
        m.message = "Thank you!"
        return WaitingState()

class CountChangeState(State):
    '''Handles returning change or refunding after RETURN'''
    name = "count_change"
    
    def on_entry(self, m):
        pass
    
    def on_event(self, e, m):
        '''If sale completed and change computed, go idle'''
        if m.selected is not None and m.balance == 0:
            m.selected = None
            return WaitingState()
        
        # Otherwise return all inserted money
        amt = m.cancel_and_return_all()
        m.message = f"Returned coins: {amt}¢"
        return WaitingState()

def build_layout():
    '''GUI build'''
    coin_row = [sg.Button(c, key=c) for c in COINS.keys()]
    # item buttons
    items1 = [sg.Button("Pot - 125¢"), sg.Button("Ecstasy - 150¢"), sg.Button("Crack - 175¢")]
    items2 = [sg.Button("Meth - 200¢"), sg.Button("LSD - 250¢")]

    # Optional Challenge 5: GUI shows the amount entered.
    info = [
        sg.Text("Balance: 0¢", key="-BAL-", size=(20,1)),
        sg.Text("State: waiting", key="-STATE-", size=(20,1)),
    ]
    
    # Optional Challenge 4: GUI shows responses in Multiline.
    msg = [sg.Multiline("Welcome", key="-MSG-", size=(42, 6), disabled=True, autoscroll=True)]

    ctl = [sg.Button("RETURN"), sg.Button("Exit")]

    return [
        [sg.Text("Vending Machine", font=("Arial", 16, "bold"))],
        coin_row,
        items1,
        items2,
        info,
        msg,
        ctl,
    ]

def event_to_signal(event):
    '''Converts a GUI event into a state machine event string'''
    if event in (sg.WINDOW_CLOSED, "Exit"):
        return None
    if event in COINS:        # "Nickel", "Dime", ...
        return event.lower()
    if event in PRODUCTS:     # "Item 1", ...
        return event
    if event == "RETURN":
        return "return"
    return None

def refresh(window, vm: StateMachine):
    '''Refreshes on-screen GUI elements to show latest state/money/message'''
    window["-BAL-"].update(f"Balance: {vm.balance}¢")
    window["-STATE-"].update(f"State: {vm.state.name}")
    window["-MSG-"].update(vm.message)

def main():
    '''Main program loop'''
    sg.theme("BlueMono")
    vm = StateMachine()

    # Creates a window and draws the initial content
    window = sg.Window("Vending Machine", build_layout(), finalize=True)
    refresh(window, vm)

    while True:
        event, _ = window.read(timeout = 50)  # Checks GUI every 50 mS
        
        # Exit event
        if event in (sg.WINDOW_CLOSED, "Exit"):
            print("Normal exit.")
            break
        
        # Determines which input event generated an action (ie: GUI or physical button)
        signal = None
        if _PI and key1 is not None and key1.is_pressed:
            signal = 'return'
        else:
            signal = event_to_signal(event)
            
        # If a valid signal occurred, send it to the state machine    
        if signal:
            vm.event = signal
            vm.update()
            
            # Auto-advance out of Dispensing/Returning with a dummy 'tick'
            if isinstance(vm.state, (DeliverProductState, CountChangeState)):
                vm.event = "tick"
                vm.update()
            refresh(window, vm)  # Update the text on the screen

    window.close()

# Main Guard - prevents main program logic from running when file is
# imported (ie: pytest).
if __name__ == "__main__":
    main()
