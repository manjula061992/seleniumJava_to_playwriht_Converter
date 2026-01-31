const { exec } = require('child_process');
const cmds = ['node -v', 'npm -v', 'npx --version', 'java -version', 'mvn -v'];
cmds.forEach(cmd => {
  exec(cmd, (err, stdout, stderr) => {
    if (err) {
      console.log(`${cmd.split(' ')[0]}: not found`);
      return;
    }
    console.log(`${cmd}:`);
    console.log(stdout || stderr);
  });
});
