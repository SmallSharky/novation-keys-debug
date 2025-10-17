# We gonna connecto to midi device (Novation Impulse) and establish a DAW mode


import mido
from dataclasses import dataclass
import time





TEST_PROPRIETARY_BULK = True
TEST_HUI_PING = False


# Now Let's group the ports by device name
# Midi Through:Midi Through Port-0 14:0
# <Device Name>:<Port Name with spaces> <Client ID>:<Port ID>
@dataclass
class MidiPortInfo:
    device_name: str
    port_name: str
    client_id: int
    port_id: int


def parse_midi_port(port_str: str) -> MidiPortInfo:
    device_port, ids = port_str.rsplit(' ', 1)
    device_name, port_name = device_port.split(':', 1)
    client_id, port_id = map(int, ids.split(':'))
    return MidiPortInfo(device_name=device_name.strip(),
                        port_name=port_name.strip(),
                        client_id=client_id,
                        port_id=port_id)


# List available MIDI input and output ports
input_ports = mido.get_input_names()
output_ports = mido.get_output_names()
inputs_info = [parse_midi_port(port) for port in input_ports]
outputs_info = [parse_midi_port(port) for port in output_ports]

# Now filter out all ports containing Impulse
impulse_inputs = [port for port in inputs_info if 'Impulse' in port.port_name]
impulse_outputs = [port for port in outputs_info if 'Impulse' in port.port_name]



print("Novation Impulse MIDI Input Ports:")
for port in impulse_inputs:
    print(f" - {port.port_name} - {port.client_id}:{port.port_id}")

print("\nNovation Impulse MIDI Output Ports:")
for port in impulse_outputs:
    print(f" - {port.port_name} - {port.client_id}:{port.port_id}")

incoming = []

# # We gonna subscribe all input ports to listen for messages
# def midi_input_callback(dev, message):
#     # global incoming
#     print(f"MIDI [{dev.port_name} | {dev.client_id}:{dev.port_id}] -> {message}")
#     incoming.append(message)


# input_ports_instances = []
# for port_info in impulse_inputs:
#     # We have to bind port_info as the first argument to function
#     # Let's use lambda for that
#     cb = lambda msg, dev=port_info: midi_input_callback(dev, msg)
#     in_port = mido.open_input(f"{port_info.device_name}:{port_info.port_name}", callback=cb)
#     input_ports_instances.append(in_port)




@dataclass
class SysexMessage:
    data: list

    @staticmethod
    def handshake():
        return SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x06, 0x01, 0x01, 0x01])

    @staticmethod
    def deassert():
        return SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x06, 0x00, 0x00, 0x00])

    @staticmethod
    def handshake_response():
        return SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x07, 0x31])


    @staticmethod
    def display_text(text: str):
        # up to 16 characters
        text = text.ljust(16)[:16]
        return SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x08] + [ord(c) for c in text])

    # @staticmethod
    # def display_value(value: int):
    #     # value as 3-digit string
    #     # text = f"{value:0>3}"[:3]
    #     # return SysexMessage([0x00, 0x20, 0x29, 0x67, 0x07] + [ord(c) for c in text])
    #     # Display one byte.

    #     return SysexMessage([0x00, 0x20, 0x29, 0x67, 0x07, value & 0x7F])


@dataclass
class ControlChangeMessage:
    channel: int
    controller: int
    value: int

    @staticmethod
    def slider_position(slider: int, position: int):
        return ControlChangeMessage(channel=0, controller=slider, value=position)

    @staticmethod
    def knob_position(knob: int, position: int):
        return ControlChangeMessage(channel=1, controller=knob, value=position)


    @staticmethod
    def led_state(led: int, state: int):
        return ControlChangeMessage(channel=0, controller=led+9, value=state)


    # @staticmethod
    # def

@dataclass
class NoteMessage:
    channel: int
    note: int
    velocity: int

def send_message(out_port, message):
    # Determine message type and send accordingly
    if isinstance(message, SysexMessage):
        msg = mido.Message('sysex', data=message.data)
    elif isinstance(message, ControlChangeMessage):
        msg = mido.Message('control_change', channel=message.channel,
                           control=message.controller, value=message.value)
    elif isinstance(message, NoteMessage):
        msg = mido.Message('note_on', channel=message.channel,
                           note=message.note, velocity=message.velocity)
    else:
        raise ValueError("Unsupported message type")
    # print(f"MIDI [{out_port}] <- {msg}")
    out_port.send(msg)

proprietary_bulk_messages = [
    # ControlChangeMessage(channel=0, controller=38, value=0),
    # ControlChangeMessage(channel=1, controller=17, value=0),
    # ControlChangeMessage(channel=0, controller=9, value=127),
    # ControlChangeMessage(channel=0, controller=10, value=127),
    # ControlChangeMessage(channel=0, controller=11, value=127),
    # ControlChangeMessage(channel=0, controller=12, value=127),
    # ControlChangeMessage(channel=0, controller=13, value=127),
    # ControlChangeMessage(channel=0, controller=14, value=127),
    # ControlChangeMessage(channel=0, controller=15, value=0),
    # ControlChangeMessage(channel=0, controller=16, value=0),
    # ControlChangeMessage(channel=0, controller=36, value=0),
    # ControlChangeMessage(channel=0, controller=35, value=0),
    # ControlChangeMessage(channel=0, controller=60, value=0),
    # ControlChangeMessage(channel=0, controller=61, value=0),
    # ControlChangeMessage(channel=0, controller=62, value=0),
    # ControlChangeMessage(channel=0, controller=63, value=0),
    # ControlChangeMessage(channel=0, controller=64, value=0),
    # ControlChangeMessage(channel=0, controller=65, value=0),
    # ControlChangeMessage(channel=0, controller=66, value=0),
    # ControlChangeMessage(channel=0, controller=67, value=0),
    # ControlChangeMessage(channel=0, controller=29, value=0),
    # ControlChangeMessage(channel=0, controller=30, value=0),
    # ControlChangeMessage(channel=0, controller=32, value=0),
    # ControlChangeMessage(channel=0, controller=28, value=127),
    # ControlChangeMessage(channel=0, controller=27, value=0),
    # ControlChangeMessage(channel=0, controller=31, value=0),
    # ControlChangeMessage(channel=1, controller=11, value=0),
    # ControlChangeMessage(channel=1, controller=12, value=0),
    # ControlChangeMessage(channel=0, controller=37, value=0),
    # ControlChangeMessage(channel=0, controller=37, value=0),
    # ControlChangeMessage(channel=0, controller=38, value=0),
    # ControlChangeMessage(channel=0, controller=28, value=127),
    # ControlChangeMessage(channel=0, controller=27, value=0),
    # ControlChangeMessage(channel=0, controller=36, value=0),
    # ControlChangeMessage(channel=0, controller=35, value=0),
    # SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x08, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20]),
    # ControlChangeMessage(channel=0, controller=37, value=127),
    # ControlChangeMessage(channel=0, controller=38, value=127),
    # ControlChangeMessage(channel=0, controller=28, value=127),
    # ControlChangeMessage(channel=0, controller=27, value=0),
    # ControlChangeMessage(channel=0, controller=36, value=0),
    # ControlChangeMessage(channel=0, controller=35, value=0),
    SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x06, 0x01, 0x01, 0x01]),
    SysexMessage(data=[0x00, 0x20, 0x29, 0x67, 0x08, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20, 0x20]),

#  14:0   Control change          0, controller 37, value 0
#  14:0   Control change          0, controller 38, value 0
#  14:0   Control change          0, controller 28, value 127
#  14:0   Control change          0, controller 27, value 0
#  14:0   Control change          0, controller 36, value 0
#  14:0   Control change          0, controller 35, value 0
#  14:0   System exclusive           F0 00 20 29 67 06 01 01 01 F7
#  14:0   System exclusive           F0 00 20 29 67 08 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 9, value 127
#  14:0   Control change          0, controller 10, value 127
#  14:0   Control change          0, controller 11, value 127
#  14:0   Control change          0, controller 12, value 127
#  14:0   Control change          0, controller 13, value 127
#  14:0   Control change          0, controller 14, value 127
#  14:0   Control change          0, controller 15, value 0
#  14:0   Control change          0, controller 16, value 0
#  14:0   Control change          1, controller 17, value 0
#  14:0   Control change          0, controller 28, value 127
#  14:0   Control change          0, controller 27, value 0
#  14:0   Control change          0, controller 36, value 0
#  14:0   Control change          0, controller 35, value 0
#  14:0   Control change          0, controller 31, value 0
#  14:0   Control change          0, controller 60, value 0
#  14:0   Control change          0, controller 61, value 0
#  14:0   Control change          0, controller 62, value 0
#  14:0   Control change          0, controller 63, value 0
#  14:0   Control change          0, controller 64, value 0
#  14:0   Control change          0, controller 65, value 0
#  14:0   Control change          0, controller 66, value 0
#  14:0   Control change          0, controller 67, value 0
#  14:0   Control change          0, controller 32, value 0
#  14:0   Control change          0, controller 30, value 0
#  14:0   Control change          0, controller 29, value 0
#  14:0   Control change          1, controller 11, value 0
#  14:0   Control change          1, controller 12, value 0
#  14:0   Control change          0, controller 8, value 108
#  14:0   Control change          0, controller 0, value 108
#  14:0   Control change          0, controller 1, value 108
#  14:0   Control change          0, controller 2, value 108
#  14:0   Control change          0, controller 3, value 108
#  14:0   Control change          0, controller 4, value 108
#  14:0   Control change          0, controller 5, value 108
#  14:0   System exclusive           F0 00 20 29 67 06 01 01 01 F7
#  14:0   System exclusive           F0 00 20 29 67 08 4C 49 56 45 20 20 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 8, value 108
#  14:0   Control change          0, controller 0, value 108
#  14:0   Control change          0, controller 1, value 108
#  14:0   Control change          0, controller 2, value 108
#  14:0   Control change          0, controller 3, value 108
#  14:0   Control change          0, controller 4, value 108
#  14:0   Control change          0, controller 5, value 108
#  14:0   Control change          0, controller 9, value 127
#  14:0   Control change          0, controller 10, value 127
#  14:0   Control change          0, controller 11, value 127
#  14:0   Control change          0, controller 12, value 127
#  14:0   Control change          0, controller 13, value 127
#  14:0   Control change          0, controller 14, value 127
#  14:0   Control change          0, controller 15, value 0
#  14:0   Control change          0, controller 16, value 0
#  14:0   Control change          1, controller 17, value 0
#  14:0   Control change          0, controller 28, value 127
#  14:0   Control change          0, controller 27, value 0
#  14:0   Control change          0, controller 36, value 0
#  14:0   Control change          0, controller 35, value 0
#  14:0   Control change          0, controller 60, value 0
#  14:0   Control change          0, controller 61, value 0
#  14:0   Control change          0, controller 62, value 0
#  14:0   Control change          0, controller 63, value 0
#  14:0   Control change          0, controller 64, value 0
#  14:0   Control change          0, controller 65, value 0
#  14:0   Control change          0, controller 66, value 0
#  14:0   Control change          0, controller 67, value 0
#  14:0   Control change          0, controller 31, value 0
#  14:0   Control change          0, controller 32, value 0
#  14:0   Control change          0, controller 30, value 0
#  14:0   Control change          0, controller 29, value 0
#  14:0   Control change          1, controller 11, value 0
#  14:0   Control change          1, controller 12, value 0
#  14:0   System exclusive           F0 00 20 29 67 08 4C 49 56 45 20 20 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   System exclusive           F0 00 20 29 67 06 01 01 01 F7
#  14:0   Control change          0, controller 8, value 108
#  14:0   Control change          0, controller 0, value 108
#  14:0   Control change          0, controller 1, value 108
#  14:0   Control change          0, controller 2, value 108
#  14:0   Control change          0, controller 3, value 108
#  14:0   Control change          0, controller 4, value 108
#  14:0   Control change          0, controller 5, value 108
#  14:0   Control change          0, controller 9, value 0
#  14:0   System exclusive           F0 00 20 29 67 08 31 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 10, value 0
#  14:0   System exclusive           F0 00 20 29 67 08 32 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 11, value 0
#  14:0   System exclusive           F0 00 20 29 67 08 33 2D 41 75 64 69 6F 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 10, value 127
#  14:0   System exclusive           F0 00 20 29 67 08 32 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 10, value 0
#  14:0   Control change          0, controller 9, value 127
#  14:0   System exclusive           F0 00 20 29 67 08 31 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 11, value 127
#  14:0   System exclusive           F0 00 20 29 67 08 33 2D 41 75 64 69 6F 20 20 20 20 20 20 20 20 20 F7
#  14:0   Control change          0, controller 10, value 127
#  14:0   System exclusive           F0 00 20 29 67 08 32 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   System exclusive           F0 00 20 29 67 08 31 2D 4D 49 44 49 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   System exclusive           F0 00 20 29 67 08 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 F7
#  14:0   System exclusive           F0 00 20 29 67 08 20 2D 20 20 20 20 20 20 20 20 20 20 20 20 20 20 F7
]



class ProprietaryController:
    def __init__(self, in_port_info, out_port_info):
        self.incoming = []
        self.__button_states = {}
        self.__led_states = {}
        self.__mute_states = {}
        self.__mute_states_solo_backup = {}
        self.__solo_channel = None
        self.__solo_mode = False
        self.__slider_values = {}
        self.__knob_values = {}
        self.__handshake_response_received = False
        self.in_port_info = in_port_info
        self.out_port_info = out_port_info
        self.in_port = mido.open_input(f"{in_port_info.device_name}:{in_port_info.port_name}", callback=self.__on_message)
        self.out_port = mido.open_output(f"{out_port_info.device_name}:{out_port_info.port_name}")

    def __send_message(self, message):
        print(f"MIDI [{self.in_port_info.port_name}] <- {message}")
        send_message(self.out_port, message)

    def __on_message(self, message):
        print(f"MIDI [{self.in_port_info.port_name}] -> {message}")
        # self.incoming.append(message)
        if message.type == 'sysex':
            self.__on_sysex_message(message)
        elif message.type == 'control_change':
            self.__on_control_change_message(message)
        elif message.type == 'note_on' or message.type == 'note_off':
            self.__on_note_message(message)
        else:
            print(f"Unknown message type: {message.type}")

    def __on_sysex_message(self, message):
        if list(message.data) == SysexMessage.handshake_response().data:
            self.__handshake_response_received = True
        else:
            print(f"SysEx: {message.data}")

    def __on_control_change_message(self, message):

        if 0 <= message.control <= 8 and message.channel == 0:
            # self.__slider_values[message.control] = message.value
            self.__on_slider_message(message)
            print(f"Slider {message.control} value={message.value}")
        elif 0 <= message.control <= 8 and message.channel == 1:
            print(f"Knob {message.control} value={message.value}")
            self.__on_knob_message(message)
        elif message.control == 34 and message.channel == 0:
            self.__on_solo_button_message(message)
            # print(f"Solo button value={message.value}")
        # elif 9 <= message.control <= 16 and message.channel == 1:
        #     print(f"Knob {message.control - 9} value={message.value}")
        elif 9 <= message.control <= 17 and message.channel == 0:
            # print(f"Button {message.control - 9} value={message.value}")
            self.__on_button_message(message)
        else:
            print(f"CC {message.channel:0>2}:{message.control:0>2} value={message.value}")


    def __on_note_message(self, message):
        print(f"Note {message.channel:0>2}:{message.note:0>2} - {message.velocity:0>3}")

    def __on_knob_message(self, message):
        i = message.control
        old = self.__knob_values.get(i, 64)
        new = message.value - 64
        new = max(min(old + new, 127), 0)
        self.__knob_values[i] = new

        self.knob(i, new)
        if old != new:
            print(f"Knob {i} moved to {new}")

    def __on_solo_button_message(self, message):
        print(f"Solo button pressed, value={not message.value}")
        # self.__solo_mode = not message.value > 0
        # if self.__solo_mode:
        #     print("Solo mode activated")
        #     self.__mute_states_solo_backup = self.__mute_states
        #     self.__mute_states
        #     for track in range(8):
        #         muted = track != self.__solo_channel
        #         self.mute(track, muted)
        # else:
        #     print("Solo mode deactivated")
        #     self.__mute_states = self.__mute_states_solo_backup
        #     for track in range(8):
        #         self.mute(track, self.__mute_states.get(track, False))

    def __on_button_message(self, message):
        i = message.control - 9
        old = self.__button_states.get(i, 0)
        new = message.value
        self.__button_states[i] = new
        if old != new and new == 0:
            self.mute_toggle(i)


    def __on_slider_message(self, message):
        i = message.control
        old = self.__slider_values.get(i, 0)
        new = message.value
        self.__slider_values[i] = new
        self.slider(i, new)
        if old != new:
            print(f"Slider {i} moved to {new}")

    def handshake(self):
        num_retries = 3
        for attempt in range(num_retries):
            self.__handshake_response_received = False
            self.__send_message(SysexMessage.handshake())
            time.sleep(0.1)
            if self.__handshake_response_received:
                return
        raise RuntimeError("Handshake response not received")

    def deassert(self):
        self.__send_message(SysexMessage.deassert())

    def close(self):
        self.in_port.close()
        self.out_port.close()

    def __del__(self):
        self.close()

    def mute(self, track: int, state: bool):
        self.__mute_states[track] = state
        # value = self.__slider_values.get(track, 0) if not state else 0
        # self.slider(track, value)
        self.display_text(f"CH {track + 1} " if track < 8 else "MASTER")
        self.led(track, 127 if state else 0)

    def mute_toggle(self, track: int):
        current_state = self.__mute_states.get(track, False)
        new_state = not current_state
        self.mute(track, new_state)

    def is_muted(self, track: int) -> bool:
        return self.__mute_states.get(track, False)

    def led(self, led: int, state: int):
        self.__led_states[led] = state
        self.__send_message(ControlChangeMessage.led_state(led, state))

    def led_toggle(self, led: int):
        current_state = self.__led_states.get(led, 0)
        new_state = 0 if current_state > 0 else 127
        self.led(led, new_state)

    def all_leds(self, state: int):
        for led in range(8):
            self.led(led, state)

    def slider(self, slider: int, position: int):
        # self.__slider_values[slider] = position
        self.__send_message(ControlChangeMessage.slider_position(slider, position))
        self.display_text(f"CH {slider + 1} " if slider < 8 else "MASTER")
        # self.display_value(position)

    def knob(self, knob: int, position: int):
        self.__send_message(ControlChangeMessage.knob_position(knob, position))

    def display_text(self, text: str):
        self.__send_message(SysexMessage.display_text(text))

    def display_clear(self):
        self.display_text("")

    # def display_value(self, value: int):
    #     self.__send_message(SysexMessage.display_value(value))

def test_hui_port(port_info: MidiPortInfo):
    with mido.open_output(f"{port_info.device_name}:{port_info.port_name}") as out_port:
        print(f"Testing HUI: {port_info.port_name}")
        # HUI ping (note 0 in with velocity 0) should produce a pong response
        for _ in range(5):
            send_message(out_port, NoteMessage(channel=0, note=0, velocity=0))
            time.sleep(1)
        time.sleep(1)
    if incoming:
        print(f"OK: {port_info.port_name}:")
        for msg in incoming:
            print(f" - {msg}")
        incoming.clear()
    else:
        print(f"FAIL: {port_info.port_name}.")


# def test_proprietary_bulk(port_info: MidiPortInfo):
#     print(f"Testing Proprietary Bulk: {port_info.port_name}")

#     with mido.open_output(f"{port_info.device_name}:{port_info.port_name}") as out_port:
#         # Send handshake first
#         incoming.clear()
#         print("Handshake...")
#         send_message(out_port, SysexMessage.handshake())
#         time.sleep(0.1)
#         response_found = False
#         for msg in incoming:
#             if list(msg.data) == SysexMessage.handshake_response().data:
#                 response_found = True
#                 break
#             else:
#                 print(f"Received unexpected message: {msg.data}, expected {SysexMessage.handshake_response().data}")
#         incoming.clear()
#         if response_found:
#             print("Handshake response received.")
#         else:
#             print("Handshake response NOT received.")
#             return
#         # Now let's play with displaying some text
#         print("Displaying text...")
#         send_message(out_port, SysexMessage.display_text("Hello, World!"))
#         time.sleep(0.1)



# for port_info in impulse_outputs:
#     if "HUI" in port_info.port_name:
#         if not TEST_HUI_PING:
#             continue
#         test_hui_port(port_info)
#     else:
#         if not TEST_PROPRIETARY_BULK:
#             continue
#         test_proprietary_bulk(port_info)



# # Close input ports
# for in_port in input_ports_instances:
#     in_port.close()


# Now let's filter out proprietary bulk ports in/out
proprietary_in_port = None
proprietary_out_port = None
for port_info in impulse_inputs:
    if "HUI" not in port_info.port_name:
        proprietary_in_port = port_info
        break
for port_info in impulse_outputs:
    if "HUI" not in port_info.port_name:
        proprietary_out_port = port_info
        break

print("\nUsing Proprietary Bulk Ports:")
print(f" Input: {proprietary_in_port.port_name} - {proprietary_in_port.client_id}:{proprietary_in_port.port_id}")
print(f" Output: {proprietary_out_port.port_name} - {proprietary_out_port.client_id}:{proprietary_out_port.port_id}")

controller = ProprietaryController(proprietary_in_port, proprietary_out_port)
print("Performing handshake...")
controller.handshake()
print("Handshake successful.")
print("Turning all LEDs ON...")
controller.all_leds(127)
time.sleep(1)
for i in range(8):
    print(f"Turning LED {i} OFF...")
    controller.led(i, 0)

# Now let's turn on LEDs one by one and display Not HUI <i>
# for i in range(8):
#     print(f"Turning LED {i} ON and displaying text...")
#     controller.led(i, 127)
#     controller.display_text(f"nHUI {i}")
#     time.sleep(0.5)
#     controller.led(i, 0)



# Now let's wait for ctrl+c
print("Entering idle mode. Press Ctrl+C to exit.")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Exiting...")
    controller.display_clear()
    controller.all_leds(0)
    controller.deassert()
