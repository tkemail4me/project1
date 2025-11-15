# Project 1 - Vending Machine GUI

Project 1 consists of two files: vending_machine_TK.py and test_vending_machine_TK.py.

This project is a vending machine simulation that I built (with lots of help from ChatGPT and Copilot) for my TPRG2131 course. The main program (vending_machine_TK.py) runs a full GUI where the user can insert coins, choose items, return money, and see messages from the machine. The whole thing is based on a proper state-machine design with four states: Waiting, Add Coins, Deliver Product, and Count Change. The machine moves between these states depending on what the user does, and the GUI always shows the current balance, the current state, and whatever the machine needs to tell the user. The program also supports Raspberry Pi hardware, so if it detects a Pi, it can use a physical button as the RETURN key and it will move a servo motor to simulate dispensing an item.

The second file in this project is test_vending_machine_TK.py, which is a full pytest test suite that checks almost every part of the machine. The tests make sure the state transitions are correct, the balance updates properly, items only dispense when there’s enough money, change is returned correctly, and that the machine resets properly after each purchase. All of these tests pass.

For optional challenges, I implemented the ones related to the GUI: the machine shows all of its responses in a Multiline text area, and it also shows the balance as coins are inserted. Overall, this project includes the full program, the automated tests, and a state chart (handed into the dropbox on DC Connect) showing how the state machine flows. It’s fully working on both desktop and Raspberry Pi.
