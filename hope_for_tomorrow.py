import numpy as np
import os

TFLITE_AVAILABLE = False
try:
    import tflite_runtime.interpreter as tflite
    TFLITE_AVAILABLE = True
except ImportError:
    try:
        import tensorflow as tf
        tflite = tf.lite
        TFLITE_AVAILABLE = True
    except ImportError:
        pass

class HopeForTomorrow:
    def __init__(self, model_path="hope_for_tomorrow.tflite", vocab_path="vocab.txt"):
        self.use_ai = TFLITE_AVAILABLE and os.path.exists(model_path) and os.path.exists(vocab_path)
        if self.use_ai:
            self.interpreter = tflite.Interpreter(model_path=model_path)
            self.interpreter.allocate_tensors()
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            with open(vocab_path, "r", encoding="utf-8") as f:
                words = [line.strip() for line in f]
            self.word_to_id = {word: i for i, word in enumerate(words)}
            self.unk_id = 1
            self.seq_len = 30
        self.labels = {0: "low", 1: "neutral", 2: "high", 3: "climate_distress"}

    def predict(self, text):
        if self.use_ai:
            return self._ai_predict(text)
        else:
            return self._keyword_predict(text), None

    def _ai_predict(self, text):
        words = text.lower().split()
        seq = [self.word_to_id.get(w, self.unk_id) for w in words]
        if len(seq) < self.seq_len:
            seq += [0] * (self.seq_len - len(seq))
        else:
            seq = seq[:self.seq_len]
        input_data = np.array([seq], dtype=np.int32)
        self.interpreter.set_tensor(self.input_details[0]['index'], input_data)
        self.interpreter.invoke()
        logits = self.interpreter.get_tensor(self.output_details[0]['index'])[0]
        label = int(np.argmax(logits))
        return self.labels[label], logits

    def _keyword_predict(self, text):
        t = text.lower()
        if any(w in t for w in ["nataka kufa", "ningependa kufa", "sitaki kuishi"]):
            return "low"
        if any(w in t for w in ["nimechoka", "sina tumaini", "niko low", "stress", "depression"]):
            return "low"
        if any(w in t for w in ["furaha", "nina amani", "shukrani", "niko poa", "happy"]):
            return "high"
        if any(w in t for w in ["mvua", "ukame", "mafuriko", "shamba limekauka", "mavuno"]):
            return "climate_distress"
        return "neutral"

CRISIS_KEYWORDS = [
    "nataka kufa", "ningependa kufa", "tayari kufa", "sitaki kuishi",
    "najitoa", "najua nitakufa", "nataka kujiua", "niko tayari kufa"
]
def contains_crisis(text):
    return any(phrase in text.lower() for phrase in CRISIS_KEYWORDS)