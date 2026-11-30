// SPDX-License-Identifier: Apache-2.0
// Dedicated MYH0002 entry point; state and native scope are bound independently.
import {run} from '../tools/bronze/myhospitals-worker.mjs';
await run('aihw_myh0002');
