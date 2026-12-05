import type { APIRoute } from "astro";
import { photoResponse } from "../../../server/camera";

export const GET: APIRoute = ({ request }) => photoResponse(request.signal);
