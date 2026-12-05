import type { APIRoute } from "astro";
import { videoResponse } from "../../../server/camera";

export const GET: APIRoute = ({ request }) => videoResponse(request.signal);
