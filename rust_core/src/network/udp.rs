pub struct Udp;

impl Udp {
    pub fn new() -> Self {
        Self
    }

    pub fn send(&self, data: &[u8], addr: &str) -> Result<(), String> {
        use std::net::UdpSocket;
        let sock = UdpSocket::bind("0.0.0.0:0").map_err(|e| e.to_string())?;
        sock.send_to(data, addr).map_err(|e| e.to_string())?;
        Ok(())
    }
}