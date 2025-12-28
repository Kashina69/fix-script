"""
PS2-Style Controller to Xbox 360 Virtual Controller Mapper

This script reads inputs from an old PS2-style USB controller and maps them
to a virtual Xbox 360 controller using vgamepad.

Requirements:
    pip install vgamepad pygame
"""

import time
import sys
from dataclasses import dataclass
from typing import Dict, Optional

try:
    import pygame
except ImportError:
    print("Error: 'pygame' library not found. Install it with: pip install pygame")
    sys.exit(1)

try:
    import vgamepad as vg
except ImportError:
    print("Error: 'vgamepad' library not found. Install it with: pip install vgamepad")
    sys.exit(1)


@dataclass
class ControllerState:
    """Stores the current state of controller inputs"""
    buttons: Dict[int, bool]
    axes: Dict[int, float]
    hats: Dict[int, tuple]
    
    def __init__(self):
        self.buttons = {}
        self.axes = {}
        self.hats = {}
    
    def has_changed_button(self, button_id: int, value: bool) -> bool:
        """Check if a button value has changed"""
        if button_id not in self.buttons or self.buttons[button_id] != value:
            self.buttons[button_id] = value
            return True
        return False
    
    def has_changed_axis(self, axis_id: int, value: float) -> bool:
        """Check if an axis value has changed significantly"""
        # Skip analog triggers (axes 5 and 6) as they should be buttons only
        # Also skip axis 3 as it's a duplicate of axis 2
        if axis_id == 3 or axis_id == 5 or axis_id == 6:
            return False
            
        threshold = 0.01  # Deadzone threshold
        if axis_id not in self.axes or abs(self.axes[axis_id] - value) > threshold:
            self.axes[axis_id] = value
            return True
        return False
    
    def has_changed_hat(self, hat_id: int, value: tuple) -> bool:
        """Check if a hat (D-pad) value has changed"""
        if hat_id not in self.hats or self.hats[hat_id] != value:
            self.hats[hat_id] = value
            return True
        return False


class OldControllerReader:
    """Handles reading inputs from the old PS2-style controller using pygame"""
    
    def __init__(self, controller_index: int = 0):
        pygame.init()
        pygame.joystick.init()
        
        # Check if any joysticks are connected
        joystick_count = pygame.joystick.get_count()
        if joystick_count == 0:
            raise Exception("No controllers detected! Please connect your controller.")
        
        # Initialize the specified controller
        if controller_index >= joystick_count:
            raise Exception(f"Controller index {controller_index} not found. Only {joystick_count} controller(s) available.")
        
        self.joystick = pygame.joystick.Joystick(controller_index)
        self.joystick.init()
        self.state = ControllerState()
        
        # Get controller info
        self.name = self.joystick.get_name()
        self.num_buttons = self.joystick.get_numbuttons()
        self.num_axes = self.joystick.get_numaxes()
        self.num_hats = self.joystick.get_numhats()
        
        # print(f"✓ Controller: {self.name}")
        # print(f"  - Buttons: {self.num_buttons}")
        # print(f"  - Axes: {self.num_axes}")
        # print(f"  - D-Pads (Hats): {self.num_hats}")
    
    def get_button_name(self, button_id: int) -> str:
        """Get friendly name for button based on PS2 layout"""
        # CUSTOM MAPPING FOR YOUR CONTROLLER
        # Adjusted based on your feedback: X->Y, Y->A, A->X, B->B
        button_names = {
            0: 'Triangle/Button4',  # Your button 0 -> Triangle (Xbox Y)
            1: 'Circle/Button2',     # Your button 1 -> Circle (Xbox B)
            2: 'Cross/Button1',      # Your button 2 -> Cross (Xbox A)
            3: 'Square/Button3',     # Your button 3 -> Square (Xbox X)
            4: 'L1',
            5: 'R1',
            6: 'L2',
            7: 'R2',
            8: 'Select',
            9: 'Start',
            10: 'L3',
            11: 'R3',
        }
        return button_names.get(button_id, f'Button{button_id}')
    
    def get_axis_name(self, axis_id: int) -> str:
        """Get friendly name for axis based on typical layout"""
        # Standard axis mapping (may vary by controller)
        axis_names = {
            0: 'LeftStick_X',
            1: 'LeftStick_Y',
            2: 'RightStick_X',
            3: 'RightStick_X_Duplicate',  # Same as axis 2
            4: 'RightStick_Y',            # Actual Y-axis
            5: 'R2_Analog',
            6: 'Z_Axis',      # Right stick X movement
            7: 'Z_Rotation',  # Right stick Y movement
        }
        return axis_names.get(axis_id, f'Axis{axis_id}')
    
    def read_events(self):
        """Generator that yields controller events when they change"""
        try:
            clock = pygame.time.Clock()
            debug_counter = 0
            
            while True:
                # Process pygame events to update joystick state
                pygame.event.pump()
                
                # DEBUG: # print all raw axis values every 100 iterations (1 second at 100Hz)
                debug_counter += 1
                if debug_counter >= 100:
                    debug_counter = 0
                    # print("\n=== RAW CONTROLLER DEBUG ===")
                    # print(f"Controller: {self.name}")
                    # print(f"Total Axes: {self.num_axes}")
                    # print(f"Total Buttons: {self.num_buttons}")
                    # print(f"Total Hats: {self.num_hats}")
                    
                    # # print all axis values
                    # print("\n--- ALL AXIS VALUES ---")
                    for axis_id in range(self.num_axes):
                        axis_value = self.joystick.get_axis(axis_id)
                        axis_name = self.get_axis_name(axis_id)
                        # print(f"Axis {axis_id} ({axis_name}): {axis_value:.4f}")
                    
                    # # print all button states
                    # print("\n--- ALL BUTTON VALUES ---")
                    # for button_id in range(self.num_buttons):
                    #     button_state = self.joystick.get_button(button_id)
                    #     button_name = self.get_button_name(button_id)
                    #     if button_state:  # Only show pressed buttons
                    #         # print(f"Button {button_id} ({button_name}): {button_state}")
                    
                    # # print all hat values
                    # print("\n--- ALL HAT VALUES ---")
                    # for hat_id in range(self.num_hats):
                    #     hat_value = self.joystick.get_hat(hat_id)
                    #     if hat_value != (0, 0):  # Only show non-neutral hats
                    #         # print(f"Hat {hat_id}: {hat_value}")
                    
                    # print("=== END DEBUG ===\n")
                
                # Check all buttons
                for button_id in range(self.num_buttons):
                    button_state = self.joystick.get_button(button_id)
                    if self.state.has_changed_button(button_id, button_state):
                        yield {
                            'type': 'button',
                            'id': button_id,
                            'name': self.get_button_name(button_id),
                            'value': button_state
                        }
                
                # Check all axes
                for axis_id in range(self.num_axes):
                    axis_value = self.joystick.get_axis(axis_id)
                    if self.state.has_changed_axis(axis_id, axis_value):
                        yield {
                            'type': 'axis',
                            'id': axis_id,
                            'name': self.get_axis_name(axis_id),
                            'value': axis_value
                        }
                
                # Check all hats (D-pads)
                for hat_id in range(self.num_hats):
                    hat_value = self.joystick.get_hat(hat_id)
                    if self.state.has_changed_hat(hat_id, hat_value):
                        yield {
                            'type': 'hat',
                            'id': hat_id,
                            'name': f'DPad{hat_id}',
                            'value': hat_value
                        }
                
                # Limit to 100 Hz polling rate
                clock.tick(100)
        
        except KeyboardInterrupt:
            return


class XboxControllerMapper:
    """Maps old controller inputs to virtual Xbox 360 controller"""
    
    def __init__(self):
        self.gamepad = vg.VX360Gamepad()
        
        # Mapping from button IDs to Xbox buttons (PS2 layout)
        # CUSTOM MAPPING FOR YOUR CONTROLLER
        self.button_mapping = {
            0: vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,           # Button 0 -> Y (Triangle)
            1: vg.XUSB_BUTTON.XUSB_GAMEPAD_B,           # Button 1 -> B (Circle)
            2: vg.XUSB_BUTTON.XUSB_GAMEPAD_A,           # Button 2 -> A (Cross)
            3: vg.XUSB_BUTTON.XUSB_GAMEPAD_X,           # Button 3 -> X (Square)
            4: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,   # L1 -> LB
            5: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,  # R1 -> RB
            8: vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,        # Select -> Back
            9: vg.XUSB_BUTTON.XUSB_GAMEPAD_START,       # Start -> Start
            10: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,  # L3 -> Left Stick
            11: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB, # R3 -> Right Stick
        }
        
        # D-Pad mapping
        self.dpad_mapping = {
            'up': vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
            'down': vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
            'left': vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
            'right': vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
        }
        
        self.current_left_stick = [0.0, 0.0]
        self.current_right_stick = [0.0, 0.0]
    
    def get_xbox_button_name(self, button_id: int, button_name: str) -> str:
        """Get Xbox button name for display"""
        # CUSTOM MAPPING FOR YOUR CONTROLLER
        name_map = {
            0: 'Y',      # Triangle
            1: 'B',      # Circle
            2: 'A',      # Cross
            3: 'X',      # Square
            4: 'LB',
            5: 'RB',
            6: 'LT (button)',
            7: 'RT (button)',
            8: 'BACK',
            9: 'START',
            10: 'Left Stick Press',
            11: 'Right Stick Press',
        }
        return name_map.get(button_id, button_name)
    
    def map_button(self, button_id: int, button_name: str, pressed: bool):
        """Map a button press/release to Xbox controller"""
        # Handle L2/R2 as triggers if they're buttons (not analog)
        if button_id == 6:  # L2 as button
            trigger_value = 255 if pressed else 0
            self.gamepad.left_trigger(value=trigger_value)
            self.gamepad.update()
            action = "pressed" if pressed else "released"
            # print(f"  → Xbox: LT {action} (trigger)")
            # print("------")
            return
        
        if button_id == 7:  # R2 as button
            trigger_value = 255 if pressed else 0
            self.gamepad.right_trigger(value=trigger_value)
            self.gamepad.update()
            action = "pressed" if pressed else "released"
            # print(f"  → Xbox: RT {action} (trigger)")
            # print("------")
            return
        
        # Map standard buttons
        if button_id in self.button_mapping:
            xbox_button = self.button_mapping[button_id]
            if pressed:
                self.gamepad.press_button(button=xbox_button)
            else:
                self.gamepad.release_button(button=xbox_button)
            self.gamepad.update()
            
            xbox_name = self.get_xbox_button_name(button_id, button_name)
            action = "pressed" if pressed else "released"
            # print(f"  → Xbox: {xbox_name} {action}")
            # print("------")
    
    def map_axis(self, axis_id: int, axis_name: str, value: float):
        """Map an axis movement to Xbox controller"""
        xbox_action = ""
        
        # Left stick X (Axis 0) - DRIFT FIX
        if axis_id == 0:
            # Apply deadzone to prevent drift around -0.02
            if abs(value) < 0.03:  # Deadzone threshold
                value = 0.0
            self.current_left_stick[0] = value
            self.gamepad.left_joystick_float(x_value_float=value, y_value_float=self.current_left_stick[1])
            xbox_action = f"Left Stick X = {value:.2f}"
        
        # Left stick Y (Axis 1) - INVERTED FIX
        elif axis_id == 1:
            # Your controller reports inverted Y, so we invert it back
            inverted_value = -value
            self.current_left_stick[1] = inverted_value
            self.gamepad.left_joystick_float(x_value_float=self.current_left_stick[0], y_value_float=inverted_value)
            xbox_action = f"Left Stick Y = {inverted_value:.2f}"
        
        # Right stick X (Axis 2) - CORRECTED MAPPING
        elif axis_id == 2:
            self.current_right_stick[0] = value
            self.gamepad.right_joystick_float(x_value_float=value, y_value_float=self.current_right_stick[1])
            xbox_action = f"Right Stick X = {value:.2f}"
            # print("------")
        
        # Right stick Y (Axis 4) - CORRECTED MAPPING
        elif axis_id == 4:
            # Your controller reports inverted Y, so we invert it back
            inverted_value = -value
            self.current_right_stick[1] = inverted_value
            self.gamepad.right_joystick_float(x_value_float=self.current_right_stick[0], y_value_float=inverted_value)
            xbox_action = f"Right Stick Y = {inverted_value:.2f}"
            # print("------")
        
        # L2 analog (Axis 5) - DISABLED (should be button only)
        elif axis_id == 5:
            # Skip analog L2 - this controller only has button L2, not analog
            return  # Don't process this axis
        
        # R2 analog (Axis 6) - DISABLED (should be button only)
        elif axis_id == 6:
            # Skip analog R2 - this controller only has button R2, not analog
            return  # Don't process this axis
        
        # Unknown axis
        else:
            xbox_action = f"{axis_name} = {value:.2f} (not mapped)"
        
        self.gamepad.update()
        
        # if xbox_action:
            # print(f"  → Xbox: {xbox_action}")
            # print("------")
    
    def map_hat(self, hat_id: int, hat_value: tuple):
        """Map D-pad (hat) to Xbox controller"""
        # Release all D-pad buttons first
        for dpad_btn in self.dpad_mapping.values():
            self.gamepad.release_button(button=dpad_btn)
        
        # hat_value is (x, y) where each can be -1, 0, or 1
        x, y = hat_value
        
        directions = []
        
        # Check vertical direction - FIXED FOR HARDWARE REVERSAL
        if y == -1:  # Hardware reports -1 for up, but we need to map it to down
            self.gamepad.press_button(button=self.dpad_mapping['down'])
            directions.append("Down")
        elif y == 1:  # Hardware reports 1 for down, but we need to map it to up
            self.gamepad.press_button(button=self.dpad_mapping['up'])
            directions.append("Up")
        
        # Check horizontal direction
        if x == -1:  # Left
            self.gamepad.press_button(button=self.dpad_mapping['left'])
            directions.append("Left")
        elif x == 1:  # Right
            self.gamepad.press_button(button=self.dpad_mapping['right'])
            directions.append("Right")
        
        self.gamepad.update()
        
        # if directions:
        #     direction_str = "+".join(directions)
        #     # print(f"  → Xbox: D-Pad {direction_str}")
        #     # print("------")
        # else:
        #     # print(f"  → Xbox: D-Pad Neutral")
        #     # print("------")
    
    def reset(self):
        """Reset the virtual controller to neutral state"""
        self.gamepad.reset()
        self.gamepad.update()


def list_controllers():
    """List all detected game controllers"""
    pygame.init()
    pygame.joystick.init()
    
    joystick_count = pygame.joystick.get_count()
    
    # print("\nDetected Controllers:")
    # print("-" * 60)
    if joystick_count == 0:
        print("  No controllers found!")
    else:
        for i in range(joystick_count):
            joystick = pygame.joystick.Joystick(i)
            joystick.init()
            # print(f"  {i}. {joystick.get_name()}")
            joystick.quit()
    # print("-" * 60)
    
    return joystick_count


def main():
    """Main function to run the controller mapper"""
    print("=" * 60)
    print("PS2-Style Controller to Xbox 360 Virtual Controller Mapper")
    print("=" * 60)
    print("\nInitializing...")
    
    try:
        # List all controllers
        controller_count = list_controllers()
        
        if controller_count == 0:
            print("\nNo controllers detected!")
            print("Please connect your controller and try again.")
            return
        
        # Select controller
        controller_index = 0
        if controller_count > 1:
            print(f"\nMultiple controllers detected. Using controller 0 by default.")
            print("To use a different controller, modify the script or pass the index.")
        
        # Initialize controller reader
        print(f"\nInitializing controller {controller_index}...")
        reader = OldControllerReader(controller_index)
        
        # Create virtual Xbox controller
        print("\nCreating virtual Xbox 360 controller...")
        mapper = XboxControllerMapper()
        
        print("✓ Virtual Xbox 360 controller created")
        print("✓ Ready to map inputs!")
        print("\nPress Ctrl+C to stop\n")
        print("-" * 60)
        
        # Main loop: read events and map them
        for event in reader.read_events():
            if event['type'] == 'button':
                state_text = "PRESSED" if event['value'] else "RELEASED"
                # # print(f"\n[BUTTON {event['id']}] {event['name']}: {state_text}")
                mapper.map_button(event['id'], event['name'], event['value'])
            
            elif event['type'] == 'axis':
                # # print(f"\n[AXIS {event['id']}] {event['name']}: {event['value']:.2f}")
                mapper.map_axis(event['id'], event['name'], event['value'])
            
            elif event['type'] == 'hat':
                # # print(f"\n[HAT {event['id']}] {event['name']}: {event['value']}")
                mapper.map_hat(event['id'], event['value'])
    
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("Shutting down...")
        mapper.reset()
        print("✓ Virtual controller reset")
        print("Goodbye!")
    
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure:")
        print("  1. Your controller is connected")
        print("  2. You have installed: pip install vgamepad pygame")
        print("  3. ViGEmBus driver is installed (required for vgamepad)")
    
    finally:
        pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("\n" + "=" * 60)
        print("CRITICAL ERROR!")
        print("=" * 60)
        print(f"\nError: {e}")
        print("\nFull error details:")
        import traceback
        traceback.print_exc()
        print("\n" + "=" * 60)
        input("\nPress Enter to close...")
    finally:
        input("\nPress Enter to exit...")

        
# pip install pyinstaller vgamepad pygame
# python -m PyInstaller --onefile --console --collect-all vgamepad --name "ControllerMapper" .\main.py
