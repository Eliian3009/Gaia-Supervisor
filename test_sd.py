import sounddevice as sd
print("sounddevice", sd.__version__)
print("devices:", len(sd.query_devices()))
print("SOUNDDEVICE_OK")
