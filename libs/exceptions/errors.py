class Pattern2DstError(Exception):
    pass


class InvalidInputError(Pattern2DstError):
    pass


class SchemaValidationError(Pattern2DstError):
    pass


class PipelineExecutionError(Pattern2DstError):
    pass
