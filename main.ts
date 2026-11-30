// News-image entry launcher.
//
// This little launcher is the doorway between the make.fun harness and the
// picture builder that lives next to it. It first asks the Python builder to
// paint the day's front page, then carries the finished PNG over to wherever
// the harness asked for the deliverables. Nothing here draws anything itself;
// it only choreographs the two steps and complains loudly if either fails.

import { spawnSync } from "node:child_process";
import { copyFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const FOLDER_OF_THIS_FILE = dirname(fileURLToPath(import.meta.url));
const BUILDER_FILENAME = "build_entry.py";
const PICTURE_FILENAME = "entry.png";
const DESTINATION_ENV_VAR = "MAKEFUN_OUTPUT_DIR";

function abortWithMessage(message: string): never {
  console.error(`news-image launcher: ${message}`);
  process.exit(1);
}

function runPictureBuilder(): void {
  const builderPath = join(FOLDER_OF_THIS_FILE, BUILDER_FILENAME);
  console.log(`news-image launcher: asking ${BUILDER_FILENAME} to paint the front page...`);
  const finished = spawnSync("python3", [builderPath], {
    cwd: FOLDER_OF_THIS_FILE,
    stdio: "inherit",
  });
  if (finished.error) {
    abortWithMessage(`the picture builder could not even start (${finished.error.message}).`);
  }
  if (finished.status !== 0) {
    abortWithMessage(`the picture builder stopped with exit code ${finished.status}.`);
  }
  console.log("news-image launcher: the front page is painted.");
}

function handOverPicture(): void {
  const destinationFolder = process.env[DESTINATION_ENV_VAR];
  if (!destinationFolder) {
    abortWithMessage(
      `no destination was given: please set the ${DESTINATION_ENV_VAR} environment variable to the folder that should receive the finished picture.`,
    );
  }
  const sourcePicture = join(FOLDER_OF_THIS_FILE, PICTURE_FILENAME);
  const targetPicture = join(destinationFolder, PICTURE_FILENAME);
  console.log(`news-image launcher: carrying ${PICTURE_FILENAME} to ${destinationFolder}...`);
  copyFileSync(sourcePicture, targetPicture);
  console.log(`news-image launcher: ${PICTURE_FILENAME} is now waiting in ${destinationFolder}.`);
}

runPictureBuilder();
handOverPicture();
