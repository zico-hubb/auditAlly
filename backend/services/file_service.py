import hashlib

def get_file_hash(file_stream) -> str:
    """Generates a SHA-256 hash of the uploaded forensic PDF."""
    sha256_hash = hashlib.sha256()
    for byte_block in iter(lambda: file_stream.read(4096), b""):
        sha256_hash.update(byte_block)
    file_stream.seek(0)  # Reset pointer for PyMuPDF
    return sha256_hash.hexdigest()

def generate_logic_hash(ai_reasoning_text: str) -> str:
    """Hashes the AI's reasoning trace to prove the audit logic hasn't been altered."""
    if not ai_reasoning_text:
        return "NO_REASONING_PROVIDED"
    return hashlib.sha256(ai_reasoning_text.encode('utf-8')).hexdigest()