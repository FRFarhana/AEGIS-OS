import unittest
from aegis.detector import AnomalyDetector

class DetectorTests(unittest.TestCase):
    def test_critical_memory_alert(self):
        alerts = AnomalyDetector().evaluate({"memory_percent": 94, "cpu_percent": 10})
        self.assertTrue(any(a["severity"] == "critical" for a in alerts))

    def test_high_cpu_alert(self):
        alerts = AnomalyDetector().evaluate({"memory_percent": 30, "cpu_percent": 95})
        self.assertTrue(any("CPU" in a["title"] for a in alerts))

    def test_normal_load_no_alert(self):
        self.assertEqual(AnomalyDetector().evaluate({"memory_percent": 40, "cpu_percent": 25}), [])

    def test_adaptive_spike_after_warmup(self):
        detector = AnomalyDetector()
        for _ in range(10):
            detector.evaluate({"memory_percent": 35, "cpu_percent": 20})
        alerts = detector.evaluate({"memory_percent": 60, "cpu_percent": 20})
        self.assertTrue(any(a["title"] == "Unusual memory activity" for a in alerts))

if __name__ == "__main__":
    unittest.main()
