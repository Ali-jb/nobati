class Refused(Exception):
    """The only expected failure. Its code is one of the errors in specs/api.yaml."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code
