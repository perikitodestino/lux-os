import type { APIRoute } from "astro";
import { videoResponse } from "../../../server/camera";
import { cameraSource } from "../../../lib/camera";

export const GET: APIRoute = ({ request, url }) => videoResponse(request.signal, cameraSource(url.searchParams.get("source")));
