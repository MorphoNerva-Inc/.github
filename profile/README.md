<a href="https://morphonerva-inc.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/hero-light.svg">
    <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/hero-light.svg" width="100%" alt="MorphoNerva, with the Triskelion mark: compute that waits for change. Animation: a few sensor pixels see a change and send spikes; the spikes reach a tile array where only the tiles they touch light up, and one result leaves. Illustration, synthetic activity, not measured data.">
  </picture>
</a>

<p align="center">
  <a href="https://morphonerva-inc.github.io"><b>Website</b></a> ·
  <a href="https://morphonerva-inc.github.io/technology/">Technology</a> ·
  <a href="https://morphonerva-inc.github.io/platform/">Platform</a> ·
  <a href="https://morphonerva-inc.github.io/research/">Research</a> ·
  <a href="https://morphonerva-inc.github.io/roadmap/">Roadmap</a> ·
  <a href="https://morphonerva-inc.github.io/collaborate/">Work with us</a> ·
  <a href="https://morphonerva-inc.github.io/about/">About</a> ·
  <a href="https://morphonerva-inc.github.io/contact/">Contact</a> ·
  <a href="https://morphonerva-inc.github.io/docs/">Docs</a>
</p>

<h3 align="center">Most sensors watch nothing happen. We build the processor that only works when something does.</h3>

<p align="center"><a href="https://morphonerva-inc.github.io/contact/"><b>Tell us your sensing problem →</b></a> &nbsp;·&nbsp; <a href="https://morphonerva-inc.github.io"><b>Visit the website →</b></a></p>


## Most sensors watch nothing happen

Always-on devices sample and process at a fixed rate, through hours of quiet rooms, healthy machines and empty skies. On a battery, a buoy or a satellite, that wasted work is the limit. Doing the same work faster doesn't help a device with a fixed energy budget. Doing less work does.

**MorphoNerva, Inc.** is building neuromorphic computing for always-on sensing at the edge: a processor core that works when its inputs change and stays quiet when they don't, and the software to program it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/frames-vs-events-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/frames-vs-events-light.svg">
  <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/frames-vs-events-light.svg" width="100%" alt="Frames versus events. A frame-based sensor sends every pixel on every tick; an event-based sensor sends a spike only for the few pixels where something moved. Illustration, synthetic activity, not measured data.">
</picture>

<sub>Fig. 02. Fixed-rate frames against events. Illustration, synthetic activity. Not measured data.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/two-clocks-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/two-clocks-light.svg">
  <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/two-clocks-light.svg" width="100%" alt="One neuron, two clocks. A fixed-rate sample clock does work on every tick. Sparse input events arrive only when something changes; a textbook leaky integrate-and-fire neuron rises with each event, leaks back between them and spikes when it crosses the threshold. Illustration, synthetic input, not measured data.">
</picture>

<sub>Fig. 03. The same scene, two ways to spend work. Illustration: textbook leaky integrate-and-fire neuron, synthetic input (seed 7). Not measured data.</sub>

## What we build

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/cards-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/cards-light.svg">
  <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/cards-light.svg" width="100%" alt="Three cards. An event-driven core that works only on change; OmniSim, a reference simulator the hardware is checked against; and OmniSDK, tools that bring a model from common frameworks through the open NIR format onto the core. All in development.">
</picture>


| Component | Role | Status |
|---|---|---|
| **MorphoNerva core** | A neuromorphic processor core that works when its inputs change and stays quiet when they don't. FPGA first, custom silicon as the goal. | In design |
| **OmniSim** | A simulator for spiking models, built as the reference our hardware is checked against. | In development |
| **OmniSDK** | Tools to bring a model from common frameworks through the open [NIR](https://github.com/neuromorphs/NIR) format onto our hardware. | In development |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/platform-flow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/platform-flow-light.svg">
  <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/platform-flow-light.svg" width="100%" alt="From model to core: your model from a common framework, then the open NIR graph, then OmniSDK, then the MorphoNerva core. OmniSim is the reference simulator the core is checked against. Neuromorphic first, heterogeneous-ready. Conceptual block diagram.">
</picture>

<sub>Fig. 05. Conceptual, block level. Neuromorphic first, heterogeneous-ready: the platform is designed so other kinds of processors can work alongside the core later. More on the <a href="https://morphonerva-inc.github.io/platform/">Platform</a> page.</sub>

**Where it matters:** machine health on pumps, fans and turbines · buoys, field stations and remote instruments on tight power budgets · event cameras for gesture and motion · small robots and drones · always-on listening for wake words and acoustic events.

## The evidence ladder

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/evidence-status-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/evidence-status-light.svg">
  <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/evidence-status-light.svg" width="100%" alt="Where the core stands today. Simulation: in progress, Prototype 0 checked on synthetic tasks. Verification: in progress, RTL compared against the reference model. Synthesis: complete, timing met, not published as numbers. Board measurement: measured on the FPGA prototype, Dec 26–27 2026 (spoken-digit test set). Deployed silicon: goal.">
</picture>

Each step is a different kind of evidence, and every figure we publish says which kind it is. **We publish performance numbers only after we've measured them on our own hardware.**

| Label | Meaning |
|---|---|
| **Measured** | Measured on our own hardware, with receipts: energy per decision on the FPGA prototype — 8.448 mJ at the reference configuration, 5.149 mJ (−39.1 %) and 4.390 mJ (−48.0 %) at the two wider configurations — for our spoken-digit recognition model on its full test set (2,264 samples, all exact), SOM rail only, on-board INA260, Dec 26–27 2026; savings confirmed on a repeat run. Nothing else we've published carries this label. |
| **Simulated** | Produced by running a model with a fixed seed. |
| **Synthetic** | Made-up example data, generated to show a behaviour. |
| **Conceptual** | A diagram of an idea or structure; not a real layout, floorplan or RTL. |
| **Illustrative** | Art that sets a scene; makes no technical claim. |

## Explore the website

| Page | What you'll find |
|---|---|
| [Home](https://morphonerva-inc.github.io) | The problem, what we build, where the core stands today |
| [Technology](https://morphonerva-inc.github.io/technology/) | Event-driven sensing and spiking neurons, frame versus event cameras |
| [Platform](https://morphonerva-inc.github.io/platform/) | The model-to-core pipeline, block by block |
| [Research](https://morphonerva-inc.github.io/research/) | Open questions, prior art in neuromorphic hardware, standards, reading list |
| [Roadmap](https://morphonerva-inc.github.io/roadmap/) | Stages from simulation to silicon, and what is next at each |
| [Work with us](https://morphonerva-inc.github.io/collaborate/) | Who we want to hear from, and application settings |
| [About](https://morphonerva-inc.github.io/about/) | Company facts and how we work |
| [Contact](https://morphonerva-inc.github.io/contact/) | Collaboration form, privacy note, security reporting |
| [Docs](https://morphonerva-inc.github.io/docs/) | Documentation preview |

## Work with us

- **Pilot partners.** Working on an always-on sensing problem? [Tell us your sensing problem](https://github.com/MorphoNerva-Inc/.github/issues/new?template=collaboration.yml) with a short public form. Please keep confidential details out of it; we follow up privately.
- **Researchers and engineers.** Spiking neural networks, digital design and verification, FPGAs, compilers, and the NIR ecosystem: start with the [Research](https://morphonerva-inc.github.io/research/) page, then use the same form.
- **Security.** Report a vulnerability as described in our [security policy](https://github.com/MorphoNerva-Inc/.github/blob/main/SECURITY.md), not in a public issue.

Our engineering repositories are private while the technology is in development. Tools, benchmarks and papers will be released here when they're ready. Follow the organization to hear about them.

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/mark-animated-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/mark-animated-light.svg">
    <img src="https://raw.githubusercontent.com/MorphoNerva-Inc/.github/main/profile/assets/mark-animated-light.svg" width="56" alt="MorphoNerva Triskelion mark">
  </picture>
</p>

<p align="center"><sub>© 2026 MorphoNerva, Inc. Registered US small business (SAM.gov). Figures are illustrations or conceptual diagrams, not measurements; the motion pauses when your system asks for reduced motion.<br><a href="https://github.com/MorphoNerva-Inc/.github/blob/main/profile/assets/SOURCES.md">Image credits</a> · <a href="https://github.com/MorphoNerva-Inc/.github/blob/main/CONTRIBUTING.md">Contributing</a> · <a href="https://github.com/MorphoNerva-Inc/.github/blob/main/CODE_OF_CONDUCT.md">Code of conduct</a> · <a href="https://github.com/MorphoNerva-Inc/.github/blob/main/SECURITY.md">Security</a></sub></p>
