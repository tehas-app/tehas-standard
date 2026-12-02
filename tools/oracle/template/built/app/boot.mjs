// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// Starts the page in a browser. The oracle imports page.mjs itself and
// never runs this.

import { Page } from "./page.mjs";

Page.start({ window, document, fetch: window.fetch.bind(window) });
