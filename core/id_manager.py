class IDManager:
	_last_id = -1
	
	@classmethod
	def get_next_id(cls) -> int:
		cls._last_id += 1
		return cls._last_id
