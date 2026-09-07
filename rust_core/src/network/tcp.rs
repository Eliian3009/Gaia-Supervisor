pub struct Tcp;

impl Tcp {
    pub fn new() -> Self {
        Self
    }

    pub fn connect(&self, host: &str, port: u16) -> Result<(), String> {
        let addr = format!("{}:{}", host, port);
        std::net::TcpStream::connect(&addr).map_err(|e| e.to_string())?;
        Ok(())
    }
}