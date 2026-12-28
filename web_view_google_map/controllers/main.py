# Copyright 2026 Domatix
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import http


class Main(http.Controller):
    @http.route("/web_view_google_map/config", type="jsonrpc", auth="user")
    def google_maps_config(self):
        icp = http.request.env["ir.config_parameter"].sudo()
        return {
            "api_key": icp.get_str("google.api_key_geocode"),
            "libraries": icp.get_str("google.maps_libraries", "geometry,places"),
            "lang": icp.get_str("google.lang_localization"),
            "region": icp.get_str("google.region_localization"),
        }
