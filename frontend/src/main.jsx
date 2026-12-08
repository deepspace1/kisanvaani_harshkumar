import React, { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  Sprout,
  Mic,
  ArrowUp,
  MessageSquare,
  Sun,
  Package,
  TrendingUp,
  Leaf,
  ShieldCheck,
  ChevronDown,
  Volume2,
  Square,
  Paperclip,
  ArrowUpRight,
  BookOpen,
  Headphones,
  LogOut,
  X,
  Check,
  LoaderCircle,
  CircleHelp,
  Globe2,
  ArrowRight,
  RefreshCw,
  UserRound,
  Clock3,
  Inbox,
  Settings2,
} from "lucide-react";
import "./style.css";

const LANGS = [
  ["en", "English"],
  ["hi", "हिन्दी"],
  ["mr", "मराठी"],
  ["te", "తెలుగు"],
  ["ta", "தமிழ்"],
  ["hi-en", "Hindi + English"],
];
const COPY = {
  en: {
    greet: "A good day starts with",
    title: "a little guidance.",
    intro: "Your fields. Your questions. Your language.",
    speak: "Ask by voice",
    record: "Tap to start speaking",
    stop: "Stop recording",
    placeholder: "Or type your question here…",
    send: "Send question",
    market: "Market prices",
    order: "My orders",
    weather: "Weather & spraying",
    crop: "Crop health",
    chat: "Your assistant",
    tickets: "Expert support",
    sources: "Sources you can check",
    empty: "Every answer starts with evidence.",
    emptySub:
      "Ask a question to see the tables, forecasts and guides behind your answer.",
    sign: "Choose demo profile",
    cancel: "Cancel",
    listen: "Listen",
    retry: "Try again",
    newchat: "New conversation",
    choose: "Choose your language",
    next: "What would you like to know?",
    today: "Your farming companion",
    loading: "Checking your question…",
    photo: "Attach crop photo",
    question: [
      "What is the soybean price in Indore today?",
      "What is the status of my latest order?",
      "Can I spray my crop tomorrow?",
      "My soybean leaves are turning yellow. What should I do?",
    ],
  },
  hi: {
    greet: "खेती की हर बात,",
    title: "आपकी अपनी आवाज़ में।",
    intro: "आपके खेत। आपके सवाल। आपकी भाषा।",
    speak: "बोलकर पूछें",
    record: "बोलना शुरू करने के लिए दबाएँ",
    stop: "रिकॉर्डिंग रोकें",
    placeholder: "या अपना सवाल यहाँ लिखें…",
    send: "सवाल भेजें",
    market: "मंडी के भाव",
    order: "मेरे ऑर्डर",
    weather: "मौसम और छिड़काव",
    crop: "फसल की सेहत",
    chat: "आपका सहायक",
    tickets: "विशेषज्ञ की मदद",
    sources: "जवाब के स्रोत",
    empty: "हर जवाब का आधार, भरोसेमंद जानकारी।",
    emptySub: "सवाल पूछें और जवाब के साथ उसके स्रोत देखें।",
    sign: "डेमो प्रोफ़ाइल चुनें",
    cancel: "रद्द करें",
    listen: "जवाब सुनें",
    retry: "फिर कोशिश करें",
    newchat: "नई बातचीत",
    choose: "अपनी भाषा चुनें",
    next: "आप क्या जानना चाहते हैं?",
    today: "आपका खेती साथी",
    loading: "आपका सवाल जाँच रहे हैं…",
    photo: "फसल की तस्वीर जोड़ें",
    question: [
      "इंदौर मंडी में आज सोयाबीन का भाव क्या है?",
      "मेरे आखिरी ऑर्डर की स्थिति क्या है?",
      "क्या मैं कल फसल पर छिड़काव कर सकता हूँ?",
      "मेरे सोयाबीन की पत्तियाँ पीली हो रही हैं। क्या करूँ?",
    ],
  },
  mr: {
    greet: "शेतीचा प्रत्येक प्रश्न,",
    title: "तुमच्या स्वतःच्या भाषेत.",
    intro: "तुमची शेती. तुमचे प्रश्न. तुमची भाषा.",
    speak: "बोलून विचारा",
    record: "बोलण्यासाठी दाबा",
    stop: "रेकॉर्डिंग थांबवा",
    placeholder: "किंवा तुमचा प्रश्न येथे लिहा…",
    send: "प्रश्न पाठवा",
    market: "बाजारभाव",
    order: "माझ्या ऑर्डर",
    weather: "हवामान आणि फवारणी",
    crop: "पिकांचे आरोग्य",
    chat: "तुमचा सहाय्यक",
    tickets: "तज्ज्ञांची मदत",
    sources: "उत्तराचे स्रोत",
    empty: "प्रत्येक उत्तराला माहितीचा आधार.",
    emptySub: "प्रश्न विचारा आणि उत्तराचे स्रोत पहा.",
    sign: "डेमो प्रोफाइल निवडा",
    cancel: "रद्द करा",
    listen: "उत्तर ऐका",
    retry: "पुन्हा प्रयत्न करा",
    newchat: "नवीन संवाद",
    choose: "तुमची भाषा निवडा",
    next: "तुम्हाला काय जाणून घ्यायचे आहे?",
    today: "तुमचा शेती साथी",
    loading: "प्रश्न तपासत आहोत…",
    photo: "पिकाचा फोटो जोडा",
    question: [
      "लासलगाव बाजारात आज कांद्याला काय भाव आहे?",
      "माझ्या ऑर्डरची स्थिती काय आहे?",
      "उद्या फवारणी करू शकतो का?",
      "माझ्या सोयाबीनची पाने पिवळी झाली आहेत. काय करावे?",
    ],
  },
  te: {
    greet: "మీ వ్యవసాయ ప్రశ్నలకు,",
    title: "మీ భాషలో సమాధానం.",
    intro: "మీ పొలం. మీ ప్రశ్నలు. మీ భాష.",
    speak: "మాట్లాడి అడగండి",
    record: "మాట్లాడటానికి నొక్కండి",
    stop: "రికార్డింగ్ ఆపండి",
    placeholder: "లేదా మీ ప్రశ్న ఇక్కడ రాయండి…",
    send: "ప్రశ్న పంపండి",
    market: "మార్కెట్ ధరలు",
    order: "నా ఆర్డర్లు",
    weather: "వాతావరణం",
    crop: "పంట ఆరోగ్యం",
    chat: "మీ సహాయకుడు",
    tickets: "నిపుణుల సహాయం",
    sources: "సమాధానానికి ఆధారాలు",
    empty: "ప్రతి సమాధానానికి ఆధారం ఉంటుంది.",
    emptySub: "ప్రశ్న అడిగి దాని ఆధారాలను చూడండి.",
    sign: "డెమో ప్రొఫైల్ ఎంచుకోండి",
    cancel: "రద్దు",
    listen: "వినండి",
    retry: "మళ్లీ ప్రయత్నించండి",
    newchat: "కొత్త సంభాషణ",
    choose: "మీ భాషను ఎంచుకోండి",
    next: "మీరు ఏమి తెలుసుకోవాలనుకుంటున్నారు?",
    today: "మీ వ్యవసాయ సహచరుడు",
    loading: "మీ ప్రశ్నను పరిశీలిస్తున్నాం…",
    photo: "పంట ఫోటో జోడించండి",
    question: [
      "ఈరోజు వరంగల్ మార్కెట్‌లో పత్తి ధర ఎంత?",
      "నా ఆర్డర్ స్థితి ఏమిటి?",
      "రేపు పంటకు మందు పిచికారీ చేయవచ్చా?",
      "నా పంట ఆకులు పసుపు రంగులోకి మారుతున్నాయి. ఏం చేయాలి?",
    ],
  },
  ta: {
    greet: "உங்கள் விவசாயக் கேள்விகள்,",
    title: "உங்கள் சொந்த மொழியில்.",
    intro: "உங்கள் நிலம். உங்கள் கேள்விகள். உங்கள் மொழி.",
    speak: "பேசிக் கேளுங்கள்",
    record: "பேசத் தொடங்க அழுத்தவும்",
    stop: "பதிவை நிறுத்து",
    placeholder: "அல்லது உங்கள் கேள்வியை இங்கே எழுதுங்கள்…",
    send: "கேள்வியை அனுப்பு",
    market: "சந்தை விலைகள்",
    order: "எனது ஆர்டர்கள்",
    weather: "வானிலை",
    crop: "பயிர் ஆரோக்கியம்",
    chat: "உங்கள் உதவியாளர்",
    tickets: "நிபுணர் உதவி",
    sources: "பதிலின் ஆதாரங்கள்",
    empty: "ஒவ்வொரு பதிலுக்கும் ஆதாரம் உண்டு.",
    emptySub: "கேள்வி கேட்டு அதன் ஆதாரங்களைப் பாருங்கள்.",
    sign: "டெமோ சுயவிவரத்தைத் தேர்ந்தெடு",
    cancel: "ரத்து",
    listen: "கேளுங்கள்",
    retry: "மீண்டும் முயற்சி",
    newchat: "புதிய உரையாடல்",
    choose: "உங்கள் மொழியைத் தேர்ந்தெடுங்கள்",
    next: "நீங்கள் என்ன தெரிந்துகொள்ள விரும்புகிறீர்கள்?",
    today: "உங்கள் விவசாயத் துணை",
    loading: "உங்கள் கேள்வியைச் சரிபார்க்கிறோம்…",
    photo: "பயிர் புகைப்படத்தை இணை",
    question: [
      "இன்று ஈரோடு சந்தையில் நிலக்கடலை விலை என்ன?",
      "எனது ஆர்டரின் நிலை என்ன?",
      "நாளை பயிருக்கு மருந்து தெளிக்கலாமா?",
      "என் பயிரின் இலைகள் மஞ்சளாகின்றன. என்ன செய்ய வேண்டும்?",
    ],
  },
};
COPY["hi-en"] = {
  ...COPY.hi,
  placeholder: "Apna sawaal yahan likhiye…",
  question: [
    "Soybean ka rate Indore mandi mein kitna hai aaj?",
    "Mere order ka status kya hai?",
    "Kal spray kar sakta hoon kya?",
    "Meri soybean ki leaves yellow ho rahi hain. Kya karun?",
  ],
};
async function api(path, options = {}) {
  const control = new AbortController();
  const timer = setTimeout(() => control.abort(), 45000);
  try {
    const res = await fetch("/api" + path, {
      credentials: "same-origin",
      ...options,
      signal: control.signal,
      headers: {
        ...(options.body instanceof FormData
          ? {}
          : { "Content-Type": "application/json" }),
        ...options.headers,
      },
    });
    if (!res.ok) {
      let body;
      try {
        body = await res.json();
      } catch {
        body = { detail: `Request failed (${res.status})` };
      }
      throw new Error(
        typeof body.detail === "string"
          ? body.detail
          : JSON.stringify(body.detail || body),
      );
    }
    if (res.headers.get("content-type")?.includes("audio")) return res.blob();
    return await res.json();
  } catch (e) {
    if (e.name === "AbortError")
      throw new Error("The request took too long. Try again.");
    throw e;
  } finally {
    clearTimeout(timer);
  }
}
const SAFE_REPLY_DEFAULTS = [
  "An expert will review the crop.",
  "Please contact your field officer for an in-person review.",
  "Please upload a clearer photo of the affected leaves.",
  "Please visit the cooperative office with your documents.",
  "Do not spray until an expert has reviewed the crop.",
];
const roleName = (role) =>
  ({
    farmer: "Farmer",
    field_officer: "Field officer",
    expert: "Expert",
    admin: "Administrator",
  })[role] || role;
function App() {
  const [language, setLanguage] = useState("en"),
    [principal, setPrincipal] = useState(null),
    [identities, setIdentities] = useState([]),
    [profile, setProfile] = useState("F0001"),
    [loginOpen, setLoginOpen] = useState(false),
    [health, setHealth] = useState(null),
    [messages, setMessages] = useState([]),
    [draft, setDraft] = useState(""),
    [pending, setPending] = useState(false),
    [error, setError] = useState(""),
    [recording, setRecording] = useState(false),
    [microphones, setMicrophones] = useState([]),
    [microphoneId, setMicrophoneId] = useState(""),
    [microphoneName, setMicrophoneName] = useState(""),
    [inputLevel, setInputLevel] = useState(0),
    [recordingUrl, setRecordingUrl] = useState(""),
    [audioBusy, setAudioBusy] = useState(""),
    [playing, setPlaying] = useState(""),
    [view, setView] = useState("assistant"),
    [tickets, setTickets] = useState([]),
    [target, setTarget] = useState(""),
    [sourceMessage, setSourceMessage] = useState(null),
    [adminStatus, setAdminStatus] = useState(null),
    [adminSources, setAdminSources] = useState([]),
    [adminBusy, setAdminBusy] = useState(""),
    [adminNotice, setAdminNotice] = useState(""),
    [identityQuery, setIdentityQuery] = useState(""),
    [replyOptions, setReplyOptions] = useState(SAFE_REPLY_DEFAULTS),
    [ticketDraft, setTicketDraft] = useState({});
  const dialog = useRef(null),
    epoch = useRef(0),
    recorder = useRef(null),
    stream = useRef(null),
    recordTimer = useRef(null),
    inputMeter = useRef(null),
    audio = useRef(null),
    file = useRef(null),
    composer = useRef(null),
    bottom = useRef(null),
    chatScroll = useRef(null),
    requestKey = useRef(null);
  const t = COPY[language] || COPY.en;
  function stopAudio() {
    if (audio.current) {
      audio.current.pause();
      URL.revokeObjectURL(audio.current.src);
      audio.current = null;
    }
    setPlaying("");
  }
  function stopInputMeter() {
    if (inputMeter.current) {
      clearInterval(inputMeter.current.timer);
      inputMeter.current.source.disconnect();
      inputMeter.current.context.close().catch(() => {});
      inputMeter.current = null;
    }
    setInputLevel(0);
  }
  async function refreshMicrophones(requestPermission = false) {
    if (!navigator.mediaDevices?.enumerateDevices) return;
    let permissionStream;
    try {
      if (requestPermission)
        permissionStream = await navigator.mediaDevices.getUserMedia({
          audio: true,
        });
      const devices = await navigator.mediaDevices.enumerateDevices();
      setMicrophones(devices.filter((device) => device.kind === "audioinput"));
    } catch (error) {
      if (requestPermission)
        setError(`Cannot access microphone: ${error.message}`);
    } finally {
      permissionStream?.getTracks().forEach((track) => track.stop());
    }
  }
  function startInputMeter(capture) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return;
    try {
      const context = new AudioContextClass();
      context.resume().catch(() => {});
      const source = context.createMediaStreamSource(capture);
      const analyser = context.createAnalyser();
      analyser.fftSize = 2048;
      source.connect(analyser);
      const samples = new Float32Array(analyser.fftSize);
      const timer = setInterval(() => {
        analyser.getFloatTimeDomainData(samples);
        const rms = Math.sqrt(
          samples.reduce((sum, value) => sum + value * value, 0) /
            samples.length,
        );
        setInputLevel(Math.min(100, Math.round(rms * 1200)));
      }, 100);
      inputMeter.current = { context, source, timer };
    } catch {
      // Recording still works in browsers without Web Audio monitoring.
    }
  }
  useEffect(() => {
    refreshMicrophones();
    const media = navigator.mediaDevices;
    const refresh = () => refreshMicrophones();
    media?.addEventListener?.("devicechange", refresh);
    return () => media?.removeEventListener?.("devicechange", refresh);
  }, []);
  useEffect(
    () => () => {
      if (recordingUrl) URL.revokeObjectURL(recordingUrl);
    },
    [recordingUrl],
  );
  function stopRecording() {
    clearTimeout(recordTimer.current);
    stopInputMeter();
    if (recorder.current?.state === "recording") recorder.current.stop();
    stream.current?.getTracks().forEach((track) => track.stop());
    setRecording(false);
  }
  useEffect(() => {
    api("/identities")
      .then((data) => setIdentities(data.identities || []))
      .catch((e) => setError(e.message));
    api("/health")
      .then(setHealth)
      .catch(() => setHealth({ status: "unavailable" }));
    api("/me")
      .then((data) => {
        if (data.principal) {
          setPrincipal(data.principal);
          loadHistory();
        }
      })
      .catch(() => {});
    return () => {
      epoch.current++;
      stopRecording();
      stopAudio();
    };
  }, []);
  useEffect(() => {
    if (!loginOpen) return;
    const previous = document.activeElement;
    const panel = dialog.current;
    const background = [...document.querySelectorAll(".sidebar,.main-shell")];
    background.forEach((node) => {
      node.inert = true;
    });
    const handle = (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        setLoginOpen(false);
      }
      if (event.key === "Tab") {
        const controls = [
          ...panel.querySelectorAll(
            'button:not([disabled]),select:not([disabled]),input:not([disabled]),[href],[tabindex="0"]',
          ),
        ];
        const first = controls[0],
          last = controls.at(-1);
        if (
          event.shiftKey &&
          (document.activeElement === first ||
            !panel.contains(document.activeElement))
        ) {
          event.preventDefault();
          last?.focus();
        } else if (
          !event.shiftKey &&
          (document.activeElement === last ||
            !panel.contains(document.activeElement))
        ) {
          event.preventDefault();
          first?.focus();
        }
      }
    };
    panel.addEventListener("keydown", handle);
    const frame = requestAnimationFrame(() =>
      panel.querySelector("select")?.focus(),
    );
    return () => {
      cancelAnimationFrame(frame);
      panel.removeEventListener("keydown", handle);
      background.forEach((node) => {
        node.inert = false;
      });
      if (previous?.isConnected) previous.focus?.();
    };
  }, [loginOpen]);
  useEffect(() => {
    document.documentElement.lang = language === "hi-en" ? "hi" : language;
  }, [language]);
  useEffect(() => {
    const container = chatScroll.current;
    container?.scrollTo({
      top: container.scrollHeight,
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "auto"
        : "smooth",
    });
  }, [messages, pending]);
  async function loadHistory() {
    const current = epoch.current;
    try {
      const data = await api("/history");
      if (current === epoch.current)
        setMessages(
          (data.messages || []).filter(
            (message) => message.safety?.approved === true,
          ),
        );
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    }
  }
  async function signIn(event) {
    event.preventDefault();
    setError("");
    try {
      const data = await api("/login", {
        method: "POST",
        body: JSON.stringify({ identity: profile }),
      });
      epoch.current++;
      stopAudio();
      stopRecording();
      setRecordingUrl("");
      setPrincipal(data.principal || data);
      setMessages([]);
      setLoginOpen(false);
      setView("assistant");
      setTickets([]);
      if (data.principal?.language && COPY[data.principal.language])
        setLanguage(data.principal.language);
      await loadHistory();
    } catch (e) {
      setError(e.message);
    }
  }
  async function signOut() {
    epoch.current++;
    stopRecording();
    stopAudio();
    setMessages([]);
    setTickets([]);
    setPending(false);
    setAudioBusy("");
    setRecordingUrl("");
    setPrincipal(null);
    setSourceMessage(null);
    setAdminStatus(null);
    setAdminSources([]);
    setAdminNotice("");
    setAdminBusy("");
    setDraft("");
    try {
      await api("/logout", { method: "POST" });
    } catch (e) {
      setError(e.message);
    }
  }
  function changeLanguage(value) {
    epoch.current++;
    stopRecording();
    stopAudio();
    setPending(false);
    setAudioBusy("");
    setRecordingUrl("");
    setLanguage(value);
  }
  async function send(event) {
    event?.preventDefault();
    if (!principal) {
      setLoginOpen(true);
      return;
    }
    if (pending || !draft.trim()) return;
    const question = draft.trim();
    if (question.length > 4000) {
      setError("Keep your question within 4,000 characters.");
      return;
    }
    const current = epoch.current;
    setPending(true);
    setError("");
    stopAudio();
    const signature = JSON.stringify({ question, language, target });
    if (!requestKey.current || requestKey.current.signature !== signature)
      requestKey.current = { signature, key: crypto.randomUUID() };
    try {
      const data = await api("/chat", {
        method: "POST",
        headers: { "Idempotency-Key": requestKey.current.key },
        body: JSON.stringify({
          question,
          language,
          ...(target ? { target_farmer_id: target } : {}),
        }),
      });
      if (current !== epoch.current) return;
      if (data.safety?.approved !== true)
        throw new Error(
          "The answer could not be verified. Try again or contact expert support.",
        );
      setMessages((old) =>
        old.some((m) => m.id === data.id)
          ? old
          : [...old, { ...data, question }],
      );
      setSourceMessage(data);
      setDraft("");
      requestKey.current = null;
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    } finally {
      if (current === epoch.current) setPending(false);
    }
  }
  async function record() {
    if (recording) {
      stopRecording();
      return;
    }
    if (!principal) {
      setLoginOpen(true);
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setError(
        "Microphone recording is unavailable in this browser. Type your question below.",
      );
      composer.current?.focus();
      return;
    }
    setError("");
    const current = epoch.current;
    try {
      setRecordingUrl("");
      stream.current = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: { ideal: 1 },
          ...(microphoneId ? { deviceId: { exact: microphoneId } } : {}),
        },
      });
      if (current !== epoch.current) {
        stream.current.getTracks().forEach((track) => track.stop());
        return;
      }
      setMicrophoneName(
        stream.current.getAudioTracks()[0]?.label ||
          "System default microphone",
      );
      refreshMicrophones();
      startInputMeter(stream.current);
      const chunks = [];
      const preferredType = [
        "audio/webm;codecs=opus",
        "audio/mp4",
        "audio/webm",
      ].find((type) => MediaRecorder.isTypeSupported(type));
      const rec = new MediaRecorder(
        stream.current,
        preferredType ? { mimeType: preferredType } : {},
      );
      recorder.current = rec;
      rec.ondataavailable = (e) => {
        if (e.data.size) chunks.push(e.data);
      };
      rec.onstop = async () => {
        setRecording(false);
        stopInputMeter();
        stream.current?.getTracks().forEach((track) => track.stop());
        if (current !== epoch.current) return;
        const blob = new Blob(chunks, { type: rec.mimeType || "audio/webm" });
        if (!blob.size || blob.size > 10 * 1024 * 1024) {
          setError(
            "Recording is empty or too large. Record again, up to 60 seconds.",
          );
          return;
        }
        setRecordingUrl(URL.createObjectURL(blob));
        setAudioBusy("transcribe");
        const form = new FormData();
        form.append(
          "file",
          blob,
          blob.type.includes("mp4") ? "question.mp4" : "question.webm",
        );
        form.append("language", language);
        try {
          const data = await api("/transcribe", { method: "POST", body: form });
          if (current === epoch.current) {
            setDraft(data.text || "");
            if (!data.text)
              setError(
                "No speech was recognized. Try again or type your question.",
              );
            composer.current?.focus();
          }
        } catch (e) {
          if (current === epoch.current) setError(e.message);
        } finally {
          if (current === epoch.current) setAudioBusy("");
        }
      };
      rec.start();
      setRecording(true);
      recordTimer.current = setTimeout(stopRecording, 60000);
    } catch (e) {
      setError(
        e.name === "NotAllowedError"
          ? "Microphone permission was denied. You can type your question below."
          : `Recording unavailable: ${e.message}`,
      );
      stopRecording();
    }
  }
  async function speak(message) {
    if (message.safety?.approved !== true) {
      setError("This answer is not approved for playback.");
      return;
    }
    if (playing === message.id) {
      stopAudio();
      return;
    }
    stopAudio();
    setError("");
    setAudioBusy(message.id);
    const current = epoch.current;
    try {
      const blob = await api("/speak", {
        method: "POST",
        body: JSON.stringify({ message_id: message.id }),
      });
      if (current !== epoch.current) return;
      const player = new Audio(URL.createObjectURL(blob));
      audio.current = player;
      player.onended = stopAudio;
      player.onerror = () => {
        stopAudio();
        setError("Audio playback failed. The text answer is still available.");
      };
      await player.play();
      setPlaying(message.id);
    } catch (e) {
      if (current === epoch.current)
        setError(`Audio unavailable: ${e.message}`);
    } finally {
      if (current === epoch.current) setAudioBusy("");
    }
  }
  async function upload(event) {
    const selected = event.target.files?.[0];
    event.target.value = "";
    if (!selected) return;
    if (!principal) {
      setLoginOpen(true);
      return;
    }
    if (
      selected.size > 10 * 1024 * 1024 ||
      !["image/jpeg", "image/png", "image/webp"].includes(selected.type)
    ) {
      setError("Choose a JPEG, PNG or WebP photo, up to 10 MiB.");
      return;
    }
    const form = new FormData();
    form.append("file", selected);
    form.append("language", language);
    const current = epoch.current;
    setPending(true);
    setError("");
    try {
      const data = await api("/photo", { method: "POST", body: form });
      if (data.safety?.approved !== true)
        throw new Error(
          "The photo response could not be verified. Please try again.",
        );
      if (current === epoch.current) {
        setMessages((old) => [
          ...old,
          { ...data, question: `📷 ${selected.name}` },
        ]);
        setSourceMessage(data);
      }
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    } finally {
      if (current === epoch.current) setPending(false);
    }
  }
  async function loadAdmin() {
    const current = epoch.current;
    const [status, sourceData] = await Promise.all([
      api("/admin/status"),
      api("/sources"),
    ]);
    if (current !== epoch.current) return;
    setAdminStatus(status);
    setAdminSources(sourceData.sources || []);
  }
  async function openView(next) {
    setView(next);
    setError("");
    if (!principal) {
      setLoginOpen(true);
      return;
    }
    const current = epoch.current;
    try {
      if (next === "tickets") {
        const data = await api("/tickets");
        if (current === epoch.current) setTickets(data.tickets || []);
        if (principal.role === "expert") {
          try {
            const choices = await api(
              "/reply-options?language=" + encodeURIComponent(language),
            );
            if (current === epoch.current)
              setReplyOptions(
                choices.options?.length ? choices.options : SAFE_REPLY_DEFAULTS,
              );
          } catch {
            if (current === epoch.current) setReplyOptions(SAFE_REPLY_DEFAULTS);
          }
        }
      }
      if (next === "admin") {
        setAdminBusy("load");
        await loadAdmin();
      }
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    } finally {
      if (current === epoch.current) setAdminBusy("");
    }
  }
  async function manageIdentity(identity) {
    if (adminBusy) return;
    const current = epoch.current;
    setAdminBusy(identity.id);
    setAdminNotice("");
    setError("");
    const enabled = identity.enabled === false;
    try {
      await api("/admin/identities/" + encodeURIComponent(identity.id), {
        method: "PATCH",
        body: JSON.stringify({ enabled }),
      });
      if (current !== epoch.current) return;
      await loadAdmin();
      const data = await api("/identities");
      if (current === epoch.current) {
        setIdentities(data.identities || []);
        setAdminNotice(
          identity.id + " " + (enabled ? "enabled" : "disabled") + ".",
        );
      }
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    } finally {
      if (current === epoch.current) setAdminBusy("");
    }
  }
  async function reindexDocuments() {
    if (adminBusy) return;
    const current = epoch.current;
    setAdminBusy("reindex");
    setAdminNotice("");
    setError("");
    try {
      const result = await api("/admin/reindex", { method: "POST" });
      if (current !== epoch.current) return;
      await loadAdmin();
      if (current === epoch.current)
        setAdminNotice(
          "Document refresh completed. " +
            (result.documents ?? adminSources.length) +
            " documents reported by the server.",
        );
    } catch (e) {
      if (current === epoch.current) setError(e.message);
    } finally {
      if (current === epoch.current) setAdminBusy("");
    }
  }
  async function ticketAction(ticket, action) {
    try {
      setError("");
      await api(`/tickets/${encodeURIComponent(ticket.id)}/${action}`, {
        method: "POST",
        body: JSON.stringify(
          action === "reply"
            ? { text: ticketDraft[ticket.id] || "", version: ticket.version }
            : {},
        ),
      });
      await openView("tickets");
    } catch (e) {
      setError(e.message);
    }
  }
  const selected = sourceMessage || messages.at(-1);
  const agentList = selected?.agents || [];
  const caps = health?.capabilities;
  return (
    <div className="workspace">
      <aside className="sidebar">
        <a
          className="brand"
          href="#"
          onClick={(e) => {
            e.preventDefault();
            setView("assistant");
          }}
        >
          <span className="brand-mark">
            <Sprout size={25} />
          </span>
          <span>
            KisanVaani<small>किसान की अपनी आवाज़</small>
          </span>
        </a>
        <div className="coop-label">KRISHISATHI COOPERATIVE</div>
        <nav aria-label="Main navigation">
          <button
            className={view === "assistant" ? "nav-item active" : "nav-item"}
            onClick={() => setView("assistant")}
          >
            <MessageSquare size={19} />
            {t.chat}
            <span className="nav-dot" />
          </button>
          <button
            className={view === "tickets" ? "nav-item active" : "nav-item"}
            onClick={() => openView("tickets")}
          >
            <Headphones size={19} />
            {t.tickets}
          </button>
          {principal?.role === "admin" && (
            <button
              className={view === "admin" ? "nav-item active" : "nav-item"}
              onClick={() => openView("admin")}
            >
              <Settings2 size={19} />
              Administration
            </button>
          )}
        </nav>
        <div className="sidebar-note">
          <div className="tiny-field">
            <Leaf size={24} />
            <span />
            <span />
            <span />
          </div>
          <h3>
            A little help.
            <br />A better harvest.
          </h3>
          <p>
            Answers from cooperative records, with people here when you need
            them.
          </p>
          <div className="note-line">
            <ShieldCheck size={15} /> Grounded in your cooperative
          </div>
        </div>
        <div className="sidebar-bottom">
          <div className="profile-avatar">
            <UserRound size={20} />
          </div>
          <div className="profile-copy">
            <strong>{principal?.id || "Welcome, farmer"}</strong>
            <span>
              {principal
                ? `${roleName(principal.role)} · ${principal.district || "Cooperative"}`
                : "Choose a profile to begin"}
            </span>
          </div>
          <button
            className="icon-button"
            aria-label={principal ? "Sign out" : t.sign}
            onClick={() => (principal ? signOut() : setLoginOpen(true))}
          >
            {principal ? <LogOut size={17} /> : <ArrowRight size={17} />}
          </button>
        </div>
      </aside>
      <div className="main-shell">
        <header className="topbar">
          <div className="mobile-brand">
            <Sprout size={25} />
            <strong>KisanVaani</strong>
          </div>
          <div className="breadcrumb">
            Workspace <span>/</span>{" "}
            <strong>
              {view === "assistant"
                ? t.chat
                : view === "tickets"
                  ? t.tickets
                  : "Administration"}
            </strong>
          </div>
          <div className="top-actions">
            <span className="connection">
              <i
                className={health?.status === "unavailable" ? "offline" : ""}
              />
              {health?.status === "unavailable"
                ? "Connecting…"
                : "Cooperative workspace"}
            </span>
            <label className="language-control">
              <Globe2 size={16} />
              <select
                aria-label={t.choose}
                value={language}
                onChange={(e) => changeLanguage(e.target.value)}
              >
                {LANGS.map(([code, label]) => (
                  <option value={code} key={code}>
                    {label}
                  </option>
                ))}
              </select>
              <ChevronDown size={13} />
            </label>
            {!principal && (
              <button
                className="sign-button"
                onClick={() => setLoginOpen(true)}
              >
                {t.sign}
                <ArrowUpRight size={14} />
              </button>
            )}
          </div>
        </header>
        <div className="mobile-nav">
          <button onClick={() => setView("assistant")}>
            <MessageSquare size={16} />
            {t.chat}
          </button>
          <button onClick={() => openView("tickets")}>
            <Headphones size={16} />
            {t.tickets}
          </button>
          {principal?.role === "admin" && (
            <button onClick={() => openView("admin")}>
              <Settings2 size={16} />
              Administration
            </button>
          )}
          {principal && (
            <button onClick={signOut} aria-label="Sign out">
              <LogOut size={16} />
              {principal.id}
            </button>
          )}
        </div>
        <main className={"content content-" + view}>
          <div className="page-heading">
            <span className="eyebrow">
              <span className="small-sun" /> {t.today}
            </span>
            <span className="dataset-date">
              <Clock3 size={13} /> 1 Dec 2026 · 21:30 IST
            </span>
          </div>
          {error && (
            <div className="error-banner" role="alert">
              <CircleHelp size={19} />
              <span>{error}</span>
              <button aria-label="Dismiss error" onClick={() => setError("")}>
                <X size={17} />
              </button>
            </div>
          )}
          {view === "assistant" ? (
            <div className="dashboard-grid">
              <section
                className="conversation-area"
                aria-label="Conversation workspace"
              >
                <div className="conversation-tools">
                  <span>
                    <MessageSquare size={15} /> {t.chat}
                  </span>
                  <button
                    onClick={() => {
                      epoch.current++;
                      stopRecording();
                      stopAudio();
                      setPending(false);
                      setAudioBusy("");
                      setMessages([]);
                      setSourceMessage(null);
                      setDraft("");
                      setRecordingUrl("");
                      setError("");
                    }}
                  >
                    {t.newchat}
                    <ArrowUpRight size={14} />
                  </button>
                </div>
                <div
                  className="chat-scroll"
                  ref={chatScroll}
                  tabIndex={0}
                  role="region"
                  aria-label="Conversation history"
                >
                  {messages.length === 0 && (
                    <div className="welcome">
                      <h1>
                        {t.greet}
                        <br />
                        <em>{t.title}</em>
                      </h1>
                      <p>{t.intro}</p>
                    </div>
                  )}
                  {messages.length === 0 ? (
                    <>
                      <div
                        className={
                          "voice-card " + (recording ? "is-recording" : "")
                        }
                      >
                        <div className="field-contours" aria-hidden="true">
                          <i />
                          <i />
                          <i />
                          <i />
                          <i />
                        </div>
                        <span className="voice-kicker">KISANVAANI VOICE</span>
                        <button
                          className="mic-button"
                          onClick={record}
                          disabled={pending || Boolean(audioBusy)}
                          aria-label={recording ? t.stop : t.speak}
                        >
                          {recording ? (
                            <Square size={27} />
                          ) : audioBusy === "transcribe" ? (
                            <LoaderCircle className="spin" size={29} />
                          ) : (
                            <Mic size={32} strokeWidth={1.7} />
                          )}
                        </button>
                        <h2>
                          {recording
                            ? t.stop
                            : audioBusy === "transcribe"
                              ? t.loading
                              : t.speak}
                        </h2>
                        <p>
                          {recording
                            ? "● Recording · up to 60 seconds"
                            : t.record}
                        </p>
                        <div className="voice-languages">
                          हिन्दी <span>·</span> मराठी <span>·</span> తెలుగు{" "}
                          <span>·</span> தமிழ் <span>·</span> English
                        </div>
                      </div>
                      <div className="suggestion-heading">
                        <h2>{t.next}</h2>
                        <span>Start with a question</span>
                      </div>
                      <div className="suggestions">
                        {[TrendingUp, Package, Sun, Leaf].map((Icon, index) => (
                          <button
                            key={index}
                            className="suggestion"
                            onClick={() => {
                              setDraft(t.question[index]);
                              composer.current?.focus();
                            }}
                          >
                            <span className={"suggestion-icon icon-" + index}>
                              <Icon size={21} />
                            </span>
                            <span>
                              <strong>
                                {[t.market, t.order, t.weather, t.crop][index]}
                              </strong>
                              <small>{t.question[index]}</small>
                            </span>
                            <ArrowUpRight className="tile-arrow" size={16} />
                          </button>
                        ))}
                      </div>
                    </>
                  ) : (
                    <div className="messages">
                      {messages.map((message, index) => (
                        <article
                          className="message-group"
                          key={message.id || index}
                        >
                          <div className="question-bubble">
                            <span className="question-label">
                              {principal?.id || "You"}
                            </span>
                            {message.question}
                          </div>
                          <div className="answer-card">
                            <div className="answer-author">
                              <span className="mini-brand">
                                <Sprout size={17} />
                              </span>
                              <strong>KisanVaani</strong>
                              <span
                                className={"outcome outcome-" + message.outcome}
                              >
                                {(message.outcome || "answer").replaceAll(
                                  "_",
                                  " ",
                                )}
                              </span>
                            </div>
                            <p className="answer-text">{message.text}</p>
                            {message.ticket_id && (
                              <div className="ticket-notice">
                                <Headphones size={16} />
                                <span>
                                  Expert request · {message.ticket_id}
                                </span>
                                <button onClick={() => openView("tickets")}>
                                  <ArrowUpRight size={16} />
                                </button>
                              </div>
                            )}
                            <div className="answer-footer">
                              <button
                                onClick={() => speak(message)}
                                disabled={!message.id || Boolean(audioBusy)}
                              >
                                {audioBusy === message.id ? (
                                  <LoaderCircle size={15} className="spin" />
                                ) : playing === message.id ? (
                                  <Square size={15} />
                                ) : (
                                  <Volume2 size={15} />
                                )}{" "}
                                {playing === message.id ? t.stop : t.listen}
                              </button>
                              <button onClick={() => setSourceMessage(message)}>
                                <BookOpen size={14} />
                                {message.sources?.length || 0} sources
                              </button>
                            </div>
                            {message.sources?.length > 0 && (
                              <div className="message-evidence">
                                <div className="inline-sources">
                                  {message.sources
                                    .slice(0, 3)
                                    .map((source, i) => (
                                      <span key={i}>
                                        {source.title || source.file}
                                      </span>
                                    ))}
                                </div>
                                <details className="mobile-source-details">
                                  <summary>View source details</summary>
                                  {message.sources.map((source, i) => (
                                    <p key={i}>
                                      <strong>
                                        {source.title || source.file}
                                      </strong>
                                      <br />
                                      {source.file}
                                      {source.locator && (
                                        <>
                                          <br />
                                          {source.locator}
                                        </>
                                      )}
                                      {source.date && (
                                        <>
                                          <br />
                                          {source.date}
                                        </>
                                      )}
                                    </p>
                                  ))}
                                </details>
                              </div>
                            )}
                          </div>
                        </article>
                      ))}
                      {pending && (
                        <div className="pending-message" role="status">
                          <LoaderCircle size={18} className="spin" />
                          {t.loading}
                        </div>
                      )}
                      <div ref={bottom} />
                    </div>
                  )}
                </div>
                <form className="composer" onSubmit={send}>
                  <details className="microphone-settings">
                    <summary>
                      <Mic size={14} /> Microphone settings{" "}
                      {recording && (
                        <meter
                          min="0"
                          max="100"
                          value={inputLevel}
                          aria-label="Live microphone level"
                        />
                      )}
                    </summary>
                    <div className="microphone-tools">
                      <label>
                        Microphone
                        <select
                          aria-label="Microphone input"
                          value={microphoneId}
                          disabled={recording || Boolean(audioBusy)}
                          onChange={(event) => {
                            setMicrophoneId(event.target.value);
                            setMicrophoneName("");
                          }}
                        >
                          <option value="">System default microphone</option>
                          {microphones
                            .filter(
                              (device) =>
                                device.deviceId &&
                                device.deviceId !== "default",
                            )
                            .map((device, index) => (
                              <option
                                key={device.deviceId}
                                value={device.deviceId}
                              >
                                {device.label || `Microphone ${index + 1}`}
                              </option>
                            ))}
                        </select>
                      </label>
                      <button
                        type="button"
                        className="microphone-refresh"
                        disabled={recording || Boolean(audioBusy)}
                        onClick={() => refreshMicrophones(true)}
                      >
                        Refresh inputs
                      </button>
                      {recording && (
                        <div className="microphone-level">
                          <meter
                            min="0"
                            max="100"
                            value={inputLevel}
                            aria-label="Microphone input level"
                          />
                          <span>
                            {inputLevel > 0
                              ? "Sound detected"
                              : "No input yet — check your microphone"}
                          </span>
                        </div>
                      )}
                      {microphoneName && <small>Input: {microphoneName}</small>}
                      {recordingUrl && (
                        <div className="recording-preview">
                          <span>Listen to your recording</span>
                          <audio
                            controls
                            src={recordingUrl}
                            aria-label="Your last microphone recording"
                          />
                          <small>
                            If you cannot hear your voice, select another
                            microphone and record again. The preview stays in
                            this tab.
                          </small>
                        </div>
                      )}
                    </div>
                  </details>
                  {principal?.role === "field_officer" && (
                    <label className="target-label">
                      Farmer record{" "}
                      <input
                        value={target}
                        onChange={(e) => setTarget(e.target.value)}
                        placeholder="Farmer ID in your district"
                        maxLength={20}
                      />
                    </label>
                  )}
                  <div className="composer-box">
                    <textarea
                      ref={composer}
                      value={draft}
                      onChange={(e) => setDraft(e.target.value)}
                      maxLength={4000}
                      rows={2}
                      placeholder={t.placeholder}
                      aria-label={t.placeholder}
                      onKeyDown={(e) => {
                        if (
                          e.key === "Enter" &&
                          !e.shiftKey &&
                          !e.nativeEvent.isComposing
                        ) {
                          e.preventDefault();
                          send();
                        }
                      }}
                    />
                    <div className="composer-bottom">
                      <div>
                        <button
                          type="button"
                          className="compose-icon"
                          onClick={() => file.current?.click()}
                          disabled={pending}
                          aria-label={t.photo}
                        >
                          <Paperclip size={19} />
                        </button>
                        <button
                          type="button"
                          className={
                            "compose-icon " + (recording ? "recording" : "")
                          }
                          onClick={record}
                          disabled={pending || Boolean(audioBusy)}
                          aria-label={recording ? t.stop : t.speak}
                        >
                          {recording ? <Square size={18} /> : <Mic size={19} />}
                        </button>
                        <span className="compose-hint">
                          {recording
                            ? "Recording…"
                            : audioBusy === "transcribe"
                              ? "Transcribing…"
                              : "Text or voice. Always your choice."}
                        </span>
                      </div>
                      <button
                        className="send-button"
                        type="submit"
                        disabled={pending || !draft.trim()}
                        aria-label={t.send}
                      >
                        {pending ? (
                          <LoaderCircle className="spin" size={19} />
                        ) : (
                          <ArrowUp size={20} />
                        )}
                      </button>
                    </div>
                  </div>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    ref={file}
                    hidden
                    onChange={upload}
                  />
                  <p className="composer-disclaimer">
                    <ShieldCheck size={12} /> Fictional cooperative data. For
                    this assignment only.
                  </p>
                </form>
              </section>
              <aside className="evidence-rail">
                <div className="evidence-heading">
                  <span className="evidence-icon">
                    <BookOpen size={19} />
                  </span>
                  <div>
                    <h2>{t.sources}</h2>
                    <p>Clear answers. Visible evidence.</p>
                  </div>
                </div>
                {selected?.sources?.length ? (
                  <div className="source-list">
                    {selected.sources.map((source, index) => (
                      <div className="source-card" key={index}>
                        <span className="source-number">
                          {String(index + 1).padStart(2, "0")}
                        </span>
                        <div>
                          <strong>{source.title || source.file}</strong>
                          <code>{source.file}</code>
                          {source.locator && <p>{source.locator}</p>}
                          {source.date && (
                            <small>
                              <Clock3 size={11} />
                              {source.date}
                            </small>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="empty-evidence">
                    <div className="paper-illustration" aria-hidden="true">
                      <Leaf size={28} />
                      <i />
                      <i />
                      <i />
                    </div>
                    <h3>{t.empty}</h3>
                    <p>{t.emptySub}</p>
                  </div>
                )}
                <div className="evidence-rule" />
                <div className="trust-item">
                  <ShieldCheck size={20} />
                  <div>
                    <h3>Checked before it reaches you</h3>
                    <p>
                      Source checks and spraying rules apply before an answer is
                      shown or spoken.
                    </p>
                  </div>
                </div>
                <div className="trust-item">
                  <Headphones size={20} />
                  <div>
                    <h3>A person when it matters</h3>
                    <p>
                      Uncertain questions go to a cooperative expert. Follow the
                      request in Expert support.
                    </p>
                  </div>
                </div>
                {agentList.length > 0 && (
                  <div className="agent-trace">
                    <span>ASSISTANCE USED</span>
                    {agentList.map((agent, i) => (
                      <small key={i}>
                        <Check size={12} />
                        {agent.replaceAll("_", " ")}
                      </small>
                    ))}
                  </div>
                )}
                <div className="capability-note">
                  <span className="status-dot" />
                  <span>
                    {caps
                      ? "Use voice, or type whenever you prefer."
                      : "Voice availability is checked when used."}
                  </span>
                </div>
              </aside>
            </div>
          ) : view === "tickets" ? (
            <section className="tickets-view">
              <div className="section-title">
                <div>
                  <h1>{t.tickets}</h1>
                  <p>Questions shared with an authorized cooperative expert.</p>
                </div>
                <button
                  className="secondary-button"
                  onClick={() => openView("tickets")}
                >
                  <RefreshCw size={16} />
                  Refresh
                </button>
              </div>
              {tickets.length === 0 ? (
                <div className="empty-tickets">
                  <Inbox size={40} />
                  <h2>No requests to show</h2>
                  <p>Your authorized expert requests will appear here.</p>
                </div>
              ) : (
                tickets.map((ticket) => (
                  <article className="ticket-card" key={ticket.id}>
                    <header>
                      <strong>{ticket.id}</strong>
                      <span className="outcome">{ticket.status}</span>
                    </header>
                    <h3>{ticket.question || ticket.reason || ticket.domain}</h3>
                    <p>{ticket.reason}</p>
                    <small>{ticket.domain}</small>
                    {ticket.answer && (
                      <p className="expert-answer">{ticket.answer}</p>
                    )}
                    {principal?.role === "expert" && (
                      <div className="ticket-actions">
                        {ticket.assigned !== principal.id && (
                          <button
                            className="secondary-button"
                            onClick={() => ticketAction(ticket, "claim")}
                          >
                            Claim request
                          </button>
                        )}
                        <p className="expert-guidance">
                          <ShieldCheck size={15} />
                          <span>
                            Treatment prescriptions require field review; choose
                            a next step. This demo supports reviewed follow-up
                            messages only.
                          </span>
                        </p>
                        <label className="expert-select-label">
                          Next step for the farmer
                          <select
                            aria-label="Expert next step"
                            disabled={ticket.assigned !== principal.id}
                            value={ticketDraft[ticket.id] || ""}
                            onChange={(e) =>
                              setTicketDraft((old) => ({
                                ...old,
                                [ticket.id]: e.target.value,
                              }))
                            }
                          >
                            <option value="">
                              Choose a reviewed next step…
                            </option>
                            {replyOptions.map((option) => (
                              <option value={option} key={option}>
                                {option}
                              </option>
                            ))}
                          </select>
                        </label>
                        <button
                          className="primary-button"
                          disabled={
                            ticket.assigned !== principal.id ||
                            !replyOptions.includes(ticketDraft[ticket.id])
                          }
                          onClick={() => ticketAction(ticket, "reply")}
                        >
                          Send next step
                        </button>
                      </div>
                    )}
                  </article>
                ))
              )}
            </section>
          ) : (
            <section className="admin-view">
              <div className="section-title">
                <div>
                  <h1>Cooperative administration</h1>
                  <p>
                    Maintain the knowledge library and demo access.
                    <br />
                    Farmer records stay outside this workspace.
                  </p>
                </div>
                <span className="admin-role">
                  <ShieldCheck size={14} />
                  Administrator
                </span>
              </div>
              {adminNotice && (
                <div className="admin-notice" role="status">
                  <Check size={17} />
                  {adminNotice}
                </div>
              )}
              {adminBusy === "load" && (
                <p className="pending-message" role="status">
                  <LoaderCircle size={17} className="spin" />
                  Loading cooperative settings…
                </p>
              )}
              <div className="admin-summary">
                <div>
                  <BookOpen size={19} />
                  <span>
                    <strong>{adminSources.length}</strong>
                    <small>Knowledge documents</small>
                  </span>
                </div>
                <div>
                  <UserRound size={19} />
                  <span>
                    <strong>{adminStatus?.identities?.length || 0}</strong>
                    <small>Demo identities</small>
                  </span>
                </div>
                <div>
                  <ShieldCheck size={19} />
                  <span>
                    <strong>
                      {Array.isArray(adminStatus?.data_quality)
                        ? adminStatus.data_quality.length
                        : "—"}
                    </strong>
                    <small>Data-quality notes</small>
                  </span>
                </div>
              </div>
              <section className="admin-section">
                <div className="admin-section-heading">
                  <div>
                    <span className="eyebrow">COOPERATIVE KNOWLEDGE</span>
                    <h2>Document library</h2>
                    <p>
                      Current guidance is kept separate from historical
                      circulars.
                    </p>
                  </div>
                  <button
                    className="secondary-button"
                    disabled={Boolean(adminBusy)}
                    onClick={reindexDocuments}
                  >
                    {adminBusy === "reindex" ? (
                      <LoaderCircle size={15} className="spin" />
                    ) : (
                      <RefreshCw size={15} />
                    )}{" "}
                    {adminBusy === "reindex"
                      ? "Refreshing…"
                      : "Refresh documents"}
                  </button>
                </div>
                <div className="document-grid">
                  {adminSources.map((doc, index) => (
                    <article
                      className="document-card"
                      key={doc.doc_id || doc.path || index}
                    >
                      <header>
                        <span className="document-icon">
                          <BookOpen size={19} />
                        </span>
                        <span
                          className={
                            "document-status " +
                            (doc.current ? "current" : "historical")
                          }
                        >
                          {doc.current ? "Current" : "Superseded"}
                        </span>
                      </header>
                      <h3>{doc.title || doc.doc_id || doc.path}</h3>
                      <code>{doc.path || doc.doc_id}</code>
                      <footer>
                        <span>Version {doc.version || "not supplied"}</span>
                        {doc.effective_from && (
                          <span>
                            <Clock3 size={11} />
                            {doc.effective_from}
                          </span>
                        )}
                      </footer>
                    </article>
                  ))}
                </div>
                {adminSources.length === 0 && adminBusy !== "load" && (
                  <p className="admin-empty">
                    No document metadata has been loaded. Refresh this workspace
                    to retry.
                  </p>
                )}
              </section>
              <section className="admin-section">
                <div className="admin-section-heading">
                  <div>
                    <span className="eyebrow">DEMO ACCESS</span>
                    <h2>Identity access</h2>
                    <p>
                      Enable or disable supplied identities. Personal and
                      financial records are not shown.
                    </p>
                  </div>
                  <label className="identity-search">
                    <UserRound size={15} />
                    <input
                      aria-label="Filter demo identities"
                      placeholder="Find ID, role or district"
                      value={identityQuery}
                      onChange={(event) => setIdentityQuery(event.target.value)}
                    />
                  </label>
                </div>
                <div className="identity-list">
                  <div className="identity-list-head">
                    <span>Identity / role</span>
                    <span>District</span>
                    <span>Access</span>
                  </div>
                  {(adminStatus?.identities || [])
                    .filter((identity) =>
                      [identity.id, identity.role, identity.district].some(
                        (value) =>
                          String(value || "")
                            .toLowerCase()
                            .includes(identityQuery.toLowerCase()),
                      ),
                    )
                    .map((identity) => (
                      <div className="identity-row" key={identity.id}>
                        <div>
                          <strong>
                            {identity.id}
                            {identity.id === principal?.id && (
                              <span className="self-label">You</span>
                            )}
                          </strong>
                          <small>{roleName(identity.role)}</small>
                        </div>
                        <span className="identity-district">
                          {identity.district || "Cooperative"}
                        </span>
                        <div className="identity-access">
                          <span
                            className={
                              "access-indicator " +
                              (identity.enabled === false
                                ? "disabled"
                                : "enabled")
                            }
                          >
                            {identity.enabled === false
                              ? "Disabled"
                              : "Enabled"}
                          </span>
                          <button
                            className={
                              "identity-toggle " +
                              (identity.enabled === false
                                ? "enable"
                                : "disable")
                            }
                            disabled={
                              Boolean(adminBusy) ||
                              identity.id === principal?.id
                            }
                            onClick={() => manageIdentity(identity)}
                            aria-label={
                              (identity.enabled === false
                                ? "Enable "
                                : "Disable ") + identity.id
                            }
                          >
                            {adminBusy === identity.id ? (
                              <LoaderCircle size={13} className="spin" />
                            ) : identity.enabled === false ? (
                              "Enable"
                            ) : (
                              "Disable"
                            )}
                          </button>
                        </div>
                      </div>
                    ))}
                </div>
                {adminStatus?.identities?.length === 0 && (
                  <p className="admin-empty">
                    No identities returned by the server.
                  </p>
                )}
                <p className="admin-footnote">
                  <ShieldCheck size={13} />
                  Your current administrator identity cannot be disabled here.
                  Access changes are checked by the server.
                </p>
              </section>
            </section>
          )}
          <footer className="page-footer">
            <span>
              <Sprout size={14} /> Rooted in evidence. Spoken in your language.
            </span>
            <span>KrishiSathi · Synthetic demonstration</span>
          </footer>
        </main>
      </div>
      {loginOpen && (
        <div
          className="modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setLoginOpen(false);
          }}
        >
          <section
            ref={dialog}
            className="login-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="login-title"
          >
            <button
              className="modal-close icon-button"
              aria-label={t.cancel}
              onClick={() => setLoginOpen(false)}
            >
              <X size={20} />
            </button>
            <div className="brand-mark">
              <Sprout size={27} />
            </div>
            <span className="eyebrow">WELCOME TO KISANVAANI</span>
            <h2 id="login-title">{t.sign}</h2>
            <p>
              Use a supplied identity to explore the fictional cooperative. Your
              role determines what you can access.
            </p>
            <form onSubmit={signIn}>
              {error && (
                <p className="login-error" role="alert">
                  {error}
                </p>
              )}
              <label htmlFor="identity">Demo identity</label>
              <select
                id="identity"
                value={profile}
                onChange={(e) => setProfile(e.target.value)}
              >
                {identities.length ? (
                  identities.map((identity) => (
                    <option value={identity.id} key={identity.id}>
                      {identity.id} · {roleName(identity.role)}
                      {identity.district ? " · " + identity.district : ""}
                    </option>
                  ))
                ) : (
                  <option value="F0001">F0001 · Farmer</option>
                )}
              </select>
              <button className="primary-button" type="submit">
                Continue <ArrowRight size={17} />
              </button>
            </form>
            <small>
              <ShieldCheck size={14} /> Demo access only. These identities are
              synthetic.
            </small>
          </section>
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")).render(<App />);
