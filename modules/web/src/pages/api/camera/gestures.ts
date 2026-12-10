import type { APIRoute } from "astro";
import { trackingResponse } from "../../../server/camera";

export const GET: APIRoute = ({ request }) => trackingResponse(request.signal, "gestures");
