from func import *
from audiofunc import *

def main() -> None:
    settings: tuple[str, str, float, int, int] = get_settings()
    file: BinaryIO = open(settings[PATH] +
                          settings[AUDIO_NAME] + ".wav", "w+b")
    header: tuple[bytes, int, int] = get_header(settings[LENGTH],
                                                settings[FREQ], settings[BITS])
    list_data: list[int] = create_audio(header, function)
    data: bytes = get_audio_data(list_data)
    file.write(header[0] + data)
    return None

if __name__ == "__main__":
   main()