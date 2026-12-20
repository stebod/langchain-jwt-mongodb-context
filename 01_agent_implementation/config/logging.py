import logging
import sys

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stderr)
    _handler.setFormatter(
        logging.Formatter("%(levelname)s [%(name)s] %(message)s")
    )
    logger.addHandler(_handler)
    logger.propagate = False

def flush_tool_logs(pending_tools, logged_tool_ids, exclude_ids = {}) -> None:
    for tool_id, tool_use in pending_tools.items():
        if tool_id in logged_tool_ids or tool_id in exclude_ids:
            continue
        logged_tool_ids.add(tool_id)
        logger.info(
            "Tool use: %s (id=%s, input=%s)",
            tool_use.get("name"),
            tool_id,
            tool_use.get("input"),
        )

