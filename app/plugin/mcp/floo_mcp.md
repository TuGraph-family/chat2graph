Connect to the remote MCP server for [Floo](https://getfloo.com/docs/guides/mcp). Floo lets an agent build and run production web apps, with hosting, Postgres, auth, scheduled jobs and storage managed through MCP. No local server needs to be started.

Set your Floo API key in the environment:

```bash
export FLOO_KEY="<your-floo-api-key>"
```

Example code to create a tool group that uses the MCP server:

```python
import os

from app.core.common.type import McpTransportType, ToolGroupType
from app.core.toolkit.mcp.mcp_service import McpService
from app.core.toolkit.tool_config import McpConfig, McpTransportConfig

floo_tool = McpService(
    mcp_config=McpConfig(
        type=ToolGroupType.MCP,
        name="Floo Tool Group",
        transport_config=McpTransportConfig(
            transport_type=McpTransportType.STREAMABLE_HTTP,
            url="https://api.getfloo.com/mcp",
            headers={"Authorization": f"Bearer {os.environ['FLOO_KEY']}"},
        ),
    )
)
```
