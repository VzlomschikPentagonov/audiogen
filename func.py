from typing import TextIO, BinaryIO
from const import *

def get_settings() -> tuple[str, str, float, int, int]:
    settings_file: TextIO = open("settings.txt") # open settings file
    settings_read: list[str] = settings_file.readlines() # read settings file
    (settings_read[PATH],
     settings_read[AUDIO_NAME]) = set_default_string(settings_read[PATH],
                                                     settings_read[AUDIO_NAME])
    settings_strings: list[str] = ["Path: ", "Name: ",
                                   "Length: ", "Sample rate: ", "Bit depth: "] # syntax strings
    ex_i: int = 0 # external integer iterable
    for i in settings_read: # iterate through settings list
        settings_read[ex_i] = i.lstrip(settings_strings[ex_i]) # strip settings syntax
        settings_read[ex_i] = settings_read[ex_i][:-1] # strip newline chars
        ex_i += 1 # increment iterable
    return (settings_read[PATH], settings_read[AUDIO_NAME],
            float(settings_read[LENGTH]), int(settings_read[FREQ]),
            int(settings_read[BITS]))

def get_header(length: float,
               samplerate: int,
               bits_sample: int) -> tuple[bytes, int, int]:
    length, samplerate, bits_sample = set_default_values(length,
                                                         samplerate,
                                                         bits_sample)
    header_file: BinaryIO = open("./bin/header", "r+b")
    header_data: list[int] = list(header_file.read())
    bytes_bloc: int = bits_sample >> 3
    bytes_sec: int = samplerate * bytes_bloc
    datasize: int = int(round(length * bytes_sec))
    datasize -= datasize % bytes_bloc
    filesize: int = datasize + HEADER_SIZE - 8
    long_var: dict[int: int] = {FS_OFF: filesize, SR_OFF: samplerate,
                                BS_OFF: bytes_sec, DS_OFF: datasize}
    short_var: dict[int: int] = {BB_OFF: bytes_bloc, BSP_OFF: bits_sample}
    for i in range(4): # write file data into header array
        for j in long_var.keys():
            header_data[i + j] = (long_var[j] >> (i << 3)) & 0xff
    for i in range(2):
        for j in short_var.keys():
            header_data[i + j] = (short_var[j] >> (i << 3)) & 0xff
    return bytes(header_data), datasize, bits_sample

def get_audio_data(data: list[int]) -> bytes:
    bytes_data: bytes = b""
    if len(data) < 2:
        return bytes_data
    datasize: int = data[-2]
    bits_sample: int = data[-1]
    for i in range(datasize // bits_sample):
        for j in range(bits_sample):
            bytes_data += bytes([(data[i] >> j) & 0xff])
    return bytes_data

def create_audio(header: tuple[bytes, int, int],
                 function: ()) -> list[int]:
    list_data: list[int] = []
    for i in range(header[DATASIZE] // (header[BIT_SAMPLE] >> 3)):
        list_data.append(function(i) & ((1 << header[BIT_SAMPLE]) - 1))
    list_data.append(header[DATASIZE])
    list_data.append(header[BIT_SAMPLE] >> 3)
    return list_data

def set_default_values(length: float,
                       samplerate: int,
                       bits_sample: int) -> tuple[float, int, int]:
    if length <= 0:
        length = LENGTH_DEFAULT
    if samplerate <= 0:
        samplerate = FREQ_DEFAULT
    if bits_sample <= 0 or bits_sample & 7 != 0:
        bits_sample = BITS_DEFAULT
    return length, samplerate, bits_sample

def set_default_string(path: str,
                       name: str) -> tuple[str, str]:
    if path == "":
        path = PATH_DEFAULT
    if name == "":
        name = NAME_DEFAULT
    return path, name