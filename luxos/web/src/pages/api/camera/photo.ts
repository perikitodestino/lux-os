import type { APIRoute } from "astro";
import { photoResponse } from "../../../server/camera";
import { cameraSource } from "../../../lib/camera";

export const GET: APIRoute = ({ request, url }) => photoResponse(request.signal, cameraSource(url.searchParams.get("source")));
