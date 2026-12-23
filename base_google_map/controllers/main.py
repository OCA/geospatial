# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import http


class Main(http.Controller):
    @http.route("/web/map_theme", type="jsonrpc", auth="user")
    def map_theme(self):
        icp = http.request.env["ir.config_parameter"].sudo()
        theme = icp.get_str("google.maps_theme", default="default")
        return {"theme": theme}

    @http.route("/web/google_autocomplete_conf", type="jsonrpc", auth="user")
    def google_autocomplete_settings(self):
        icp = http.request.env["ir.config_parameter"].sudo()
        is_lang_restrict = icp.get_bool("web_google_maps.autocomplete_lang_restrict")
        lang = icp.get_str("web_google_maps.lang_localization")
        result = {}
        if is_lang_restrict and lang:
            result["language"] = lang
        return result
