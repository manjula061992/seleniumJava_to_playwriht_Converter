Write-Host "Checking environment for converter prerequisites..."

try {
    $node = node -v
    Write-Host "Node:" $node
} catch {
    Write-Host "Node not found in PATH"
}

try {
    $npm = npm -v
    Write-Host "npm:" $npm
} catch {
    Write-Host "npm not found in PATH"
}

try {
    $npx = npx --version
    Write-Host "npx:" $npx
} catch {
    Write-Host "npx not found in PATH"
}

try {
    $java = java -version 2>&1
    Write-Host "Java:" $java
} catch {
    Write-Host "Java not found in PATH"
}

try {
    $mvn = mvn -v
    Write-Host "Maven:" $mvn
} catch {
    Write-Host "Maven not found in PATH"
}

Write-Host "Check complete. Install Node, npm, Playwright, Java, and Maven as required."
