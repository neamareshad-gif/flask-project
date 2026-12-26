// ==========================================
// AbaMelaAI Voice Assistant (static/voice.js)
// ==========================================

document.addEventListener("DOMContentLoaded", () => {
    const voiceBtn = document.getElementById("voice-btn") || document.getElementById("mic-btn");
    const chatInput = document.getElementById("user-input") || document.getElementById("chat-input") || document.querySelector("textarea, input[type='text']");

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        console.warn("ይህ ብራውዘር የድምፅ መቀበያ (Speech Recognition) አይደግፍም።");
        if (voiceBtn) voiceBtn.style.display = "none";
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "am-ET"; // ለአማርኛ ድምፅ (ወይም 'en-US' ለእንግሊዝኛ)
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    let isListening = false;

    if (voiceBtn) {
        voiceBtn.addEventListener("click", (e) => {
            e.preventDefault();
            if (isListening) {
                recognition.stop();
            } else {
                try {
                    recognition.start();
                } catch (err) {
                    console.error("የድምፅ መቀበያ ስህተት:", err);
                }
            }
        });
    }

    recognition.onstart = () => {
        isListening = true;
        if (voiceBtn) {
            voiceBtn.classList.add("listening", "active");
            voiceBtn.style.backgroundColor = "#ff4b4b"; // ሲያዳምጥ ቀይ ይሆናል
        }
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        if (chatInput) {
            chatInput.value = transcript;
            chatInput.focus();
            
            // መልዕክቱን በቀጥታ እንዲልክ ከተፈለገ ከታች ያለውን መስመር // አንሳለት
            // const sendBtn = document.getElementById("send-btn");
            // if (sendBtn) sendBtn.click();
        }
    };

    recognition.onerror = (event) => {
        console.error("የድምፅ ስህተት ተፈጥሯል:", event.error);
        isListening = false;
        resetVoiceButton();
    };

    recognition.onend = () => {
        isListening = false;
        resetVoiceButton();
    };

    function resetVoiceButton() {
        if (voiceBtn) {
            voiceBtn.classList.remove("listening", "active");
            voiceBtn.style.backgroundColor = "";
        }
    }
});

// የአባ መላ ምላሽን በድምፅ ማንበቢያ (Text-to-Speech)


// የአባ መላ ምላሽን በድምፅ ማንበቢያ (ለ APK እና ለ Chrome Browser)


// የአባ መላ ምላሽን እና Read Aloud በድምፅ ማንበቢያ (ለዋናው APK እና ለ Chrome)
function speak(text) {
    if (!text) return;

    // 1. በዋናው AbaMelaAI APK ውስጥ ከሆነ የአንድሮይድ TTS ይጠቀማል
    if (window.AndroidTTS && typeof window.AndroidTTS.speak === "function") {
        window.AndroidTTS.speak(text);
        return;
    }

    // 2. በ Chrome Browser ውስጥ ከሆነ የብራውዘሩን ድምፅ ይጠቀማል
    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = "am-ET";
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        window.speechSynthesis.speak(utterance);
    }
}

function speakAbaMelaResponse(text) {
    speak(text);
}






