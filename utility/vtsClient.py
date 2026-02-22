import json
import asyncio
import websockets

class VTSClient:
    def __init__(self):
        self.url = "ws://localhost:8001"
        self.ws = None
        self.plugin_info = {
            "plugin_name": "tes-vts",
            "developer": "zidney",
            "token": "3791d41d5d353c0bf9fb0c71137470a9b9f02a47a2b0712f974fcad41cd1aa82"
        }

    async def connect(self):
        self.ws = await websockets.connect(self.url)

        auth_payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "AuthID",
            "messageType": "AuthenticationRequest",
            "data": {
                "pluginName": self.plugin_info["plugin_name"],
                "pluginDeveloper": self.plugin_info["developer"],
                "authenticationToken": self.plugin_info["token"]
            }
        }
        await self.ws.send(json.dumps(auth_payload))
        return json.loads(await self.ws.recv())

    async def getModel(self):
        if not self.ws:
            print("Koneksi belum dibuka!")
            return

        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "ModelID",
            "messageType": "CurrentModelRequest"
        }

        await self.ws.send(json.dumps(payload))
        return json.loads(await self.ws.recv())

    async def getHotkeyList(self):
        if not self.ws:
            print("Koneksi belum dibuka!")
            return

        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "SomeID",
            "messageType": "HotkeysInCurrentModelRequest",
        }

        await self.ws.send(json.dumps(payload))
        return json.loads(await self.ws.recv())

    async def executeHotkey(self, hotkeyId):
        if not self.ws:
            print("Koneksi belum dibuka!")
            return

        # pake id aja biar gampang
        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "SomeID",
            "messageType": "HotkeyTriggerRequest",
            "data": {
                "hotkeyID": hotkeyId,
            }
        }

        await self.ws.send(json.dumps(payload))
        return json.loads(await self.ws.recv())

    async def getParameterList(self):
        if not self.ws:
            print("Koneksi belum dibuka!")
            return

        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "SomeID",
            "messageType": "InputParameterListRequest",
        }

        await self.ws.send(json.dumps(payload))
        return json.loads(await self.ws.recv())

    async def injectParameter(self, parameterName, value):
        if not self.ws:
            print("Koneksi belum dibuka!")
            return

        payload = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "SomeID",
            "messageType": "InjectParameterDataRequest",
            "data": {
                "mode": "set",
                "parameterValues": [
                    {
                        "id": parameterName,
                        "value": value,
                        "weight": 1
                    }
                ]
            }
        }

        await self.ws.send(json.dumps(payload))
        return json.loads(await self.ws.recv())

    async def close(self):
        if self.ws:
            await self.ws.close()

# # --- Cara Pakainya ---
# async def main():
#     vts = VTSClient()

#     # 1. Connect & Auth
#     await vts.connect()
#     # print("Auth Response:", json.dumps(auth_res, indent=4))

#     # 2. Ambil Model (Tanpa perlu connect lagi)
#     # model_res = await vts.get_model()
#     # print("Model Response:", json.dumps(model_res, indent=4))

#     hotkeys = await vts.getHotkeyList()
#     print("Hotkeys List Response:", json.dumps(hotkeys, indent=4))

#     resExcHotkey = await vts.executeHotkey("bec785d3ee134194acb408ae7954580d")

#     print("Response execute hotkey:", json.dumps(resExcHotkey, indent=4))

#     await vts.close()

# asyncio.run(main())
