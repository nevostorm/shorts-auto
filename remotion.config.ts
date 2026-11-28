import { Config } from "@remotion/cli/config";

Config.setEntryPoint("src/index.ts");
Config.setVideoImageFormat("jpeg");
// WebGL logiciel : fonctionne partout (PC, serveurs sans carte graphique, GitHub Actions)
Config.setChromiumOpenGlRenderer("swangle");
Config.setConcurrency(2);
