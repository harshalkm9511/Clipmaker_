Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.SetOutputToWaveFile("c:\Users\Lenovo\OneDrive\Desktop\Clipmaker\ai-video-clip-platform\backend\test_audio.wav")
$synth.Speak("Hello everybody. Today we are testing the clipmaker platform. This is a very important test. We want to see if the hooks are optimized, the video is reframed, and the subtitles are burned in. Thank you for watching.")
$synth.Dispose()
