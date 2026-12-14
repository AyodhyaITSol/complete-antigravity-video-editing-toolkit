import {Config} from '@remotion/cli/config';
// 'swangle' = software WebGL that works on machines without a GPU. On a GPU machine try 'angle' or 'vulkan'.
Config.setChromiumOpenGlRenderer('swangle');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setCodec('h264');
Config.setCrf(18);
Config.setPixelFormat('yuv420p');
Config.setConcurrency(3);
Config.setOverwriteOutput(true);
Config.setPublicDir('./public');
