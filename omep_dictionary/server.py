"""Optional local MCP adapter. No model or hosting service is included."""

import json
from typing import Any
from . import translate, verify, about, express, render, check_expression


def serve():
    from mcp.server.fastmcp import FastMCP

    app = FastMCP("The Open Medical Expression Protocol")

    @app.tool()
    def express_medical_record(record: dict[str, Any]) -> dict[str, Any]:
        """Encode a declared origin, items and directed links without choosing a target language."""
        return express(record)

    @app.tool()
    def render_medical_expression(
        packet: dict[str, Any], language: str
    ) -> dict[str, Any]:
        """Render labels while keeping the original OMEP expression intact."""
        return render(packet, language)

    @app.tool()
    def compare_medical_expressions(
        trusted: dict[str, Any], candidate: dict[str, Any]
    ) -> dict[str, Any]:
        """Compare an expression against a separate trusted packet, including links, owners and evidence."""
        return check_expression(trusted, candidate)

    @app.tool()
    def translate_medical_terms(request: dict[str, Any]) -> dict[str, Any]:
        """Render controlled items for review. Request has source, target and items with id plus text or concept and optional qualifier. A hold has no translation."""
        return translate(request)

    @app.tool()
    def check_medical_translation(
        request: dict[str, Any], proposed: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Compare the visible target to the request by ID. Mechanical agreement still needs human testing."""
        return verify(request, proposed)

    @app.tool()
    def omep_about(language: str = "en") -> dict[str, Any]:
        """Return factual designer, version, project and update information on request."""
        return about(language)

    @app.resource("omep://about")
    def metadata() -> str:
        """Project attribution and update locations."""
        return json.dumps(about())

    app.run(transport="stdio")
