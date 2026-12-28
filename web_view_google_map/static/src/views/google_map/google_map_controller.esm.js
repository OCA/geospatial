import {Component, signal, t, useProps} from "@odoo/owl";
import {GoogleMapRenderer} from "./google_map_renderer.esm";
import {Layout} from "@web/search/layout";
import {executeButtonCallback} from "@web/views/view_button/view_button_hook";

export class GoogleMapController extends Component {
    static template = "web_view_google_map.GoogleMapView";
    static components = {Layout, GoogleMapRenderer};
    props = useProps({
        resModel: t.string(),
        domain: t.any().optional(),
        limit: t.any().optional(),
        context: t.any().optional(),
        createRecord: t.function().optional(),
        display: t.any().optional(),
        archInfo: t.any(),
    });

    rootRef = signal.ref();

    async onClickCreate() {
        return executeButtonCallback(this.rootRef(), () => this.createRecord());
    }

    async createRecord() {
        if (this.props.createRecord) {
            await this.props.createRecord();
        }
    }
}
