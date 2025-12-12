import os
import json
import threading
from datetime import datetime


class StructuredSessionLogger:
	"""Logger sesi terstruktur dengan output JSON Lines untuk real-time dan ringkasan akhir per sesi."""

	def __init__(self, session_id: str, steps_log_path: str = 'logs/steps.log', sessions_log_path: str = 'logs/sessions.log'):
		self.session_id = session_id
		self.steps = []
		self.start_time = datetime.utcnow()
		self.steps_log_path = steps_log_path
		self.sessions_log_path = sessions_log_path
		self._lock = threading.Lock()
		os.makedirs(os.path.dirname(self.steps_log_path), exist_ok=True)
		# Pastikan file tersedia
		for path in (self.steps_log_path, self.sessions_log_path):
			if not os.path.exists(path):
				with open(path, 'a', encoding='utf-8') as _:
					pass

	def _now_iso(self) -> str:
		return datetime.utcnow().isoformat() + 'Z'

	def _truncate(self, value, limit=200):
		if value is None:
			return None
		text = str(value)
		return text if len(text) <= limit else text[:limit] + '…'

	def add_step(self, step_number: int, description: str, status: str = 'pending', error_detail: str | None = None, data_sample=None):
		"""Tambahkan satu langkah ke log sesi dan tulis ke steps.log (real-time)."""
		entry = {
			"step": step_number,
			"deskripsi": description,
			"timestamp": self._now_iso(),
			"status": status,
			"error_detail": self._truncate(error_detail) if error_detail else None,
			"data_sample": self._truncate(data_sample) if data_sample is not None else None,
		}
		with self._lock:
			self.steps.append(entry)
			# Tulis baris real-time ke steps.log
			line = json.dumps({
				"sessionId": self.session_id,
				"event": "step",
				"payload": entry
			}, ensure_ascii=False)
			with open(self.steps_log_path, 'a', encoding='utf-8') as f:
				f.write(line + "\n")
		return entry

	def finalize(self, final_status: str = 'success'):
		"""Simpan ringkasan akhir per sesi ke sessions.log tanpa menghapus steps.log."""
		finished_at = datetime.utcnow()
		summary = {
			"sessionId": self.session_id,
			"startedAt": self.start_time.isoformat() + 'Z',
			"finishedAt": finished_at.isoformat() + 'Z',
			"durationMs": int((finished_at - self.start_time).total_seconds() * 1000),
			"status": final_status,
			"steps": self.steps,
		}
		with self._lock:
			with open(self.sessions_log_path, 'a', encoding='utf-8') as f:
				f.write(json.dumps(summary, ensure_ascii=False) + "\n")
			# Juga tulis event selesai ke steps.log untuk menandai akhir sesi
			with open(self.steps_log_path, 'a', encoding='utf-8') as f:
				f.write(json.dumps({
					"sessionId": self.session_id,
					"event": "finalize",
					"payload": {
						"timestamp": self._now_iso(),
						"status": final_status
					}
				}, ensure_ascii=False) + "\n")
		return summary


