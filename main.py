from direct.showbase.ShowBase import ShowBase
from panda3d.core import CardMaker, DirectionalLight, AmbientLight, WindowProperties, Vec3, TextureStage, TextNode
import simplepbr
from direct.task import Task


def create_label(text, position):
    tn = TextNode('label')
    tn.setText(text)
    tn.setAlign(TextNode.A_center)
    tn.setTextColor(1, 1, 1, 1)  # White
    tn_node = render.attachNewNode(tn) # type: ignore
    tn_node.setScale(0.5)
    tn_node.setPos(position)
    tn_node.setBillboardAxis()  # Always face camera
    return tn_node

class MyApp(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        self.render.setShaderAuto()

        # Initialize PBR rendering
        simplepbr.init()

        # # Load the glTF model
        # model = self.loader.load_model("glTF/DamagedHelmet.gltf")
        # model.reparent_to(self.render)

        # Load textures
        base_color = self.loader.loadTexture("glTF/Default_albedo.jpg")
        normal_map = self.loader.loadTexture("glTF/Default_normal.jpg")
        ao_map = self.loader.loadTexture("glTF/Default_AO.jpg")
        metalrough_map = self.loader.loadTexture("glTF/Default_metalRoughness.jpg")

        # Normal and AO texture stages
        normal_stage = TextureStage("normal")
        normal_stage.setMode(TextureStage.MNormal)

        ao_stage = TextureStage("ao")
        ao_stage.setMode(TextureStage.MModulate)

        metalrough_stage = TextureStage("metalrough")
        metalrough_stage.setMode(TextureStage.MGloss)  # MGloss = roughness/metallic 

        # === Helmet 1: Base Color Only ===
        helmet1 = self.loader.load_model("glTF/DamagedHelmet.gltf")
        helmet1.clear_material()
        helmet1.clear_texture()
        helmet1.setTexture(TextureStage.getDefault(), base_color)
        helmet1.setTexture(metalrough_stage, metalrough_map)
        helmet1.set_shader_auto()
        helmet1.reparent_to(self.render)
        helmet1.set_pos(-6, 10, 0)
        create_label("Base Color Only", Vec3(-6, 10, 3))

        # === Helmet 2: Base + Normal Map ===
        helmet2 = self.loader.load_model("glTF/DamagedHelmet.gltf")
        helmet2.clear_material()
        helmet2.clear_texture()
        helmet2.setTexture(TextureStage.getDefault(), base_color)
        helmet2.setTexture(normal_stage, normal_map)
        helmet2.setTexture(metalrough_stage, metalrough_map)
        helmet2.set_shader_auto()
        helmet2.reparent_to(self.render)
        helmet2.set_pos(-2, 10, 0)
        create_label("Base + Normal Map", Vec3(-2, 10, 3))

        # === Helmet 3: Base + Normal + AO ===
        helmet3 = self.loader.load_model("glTF/DamagedHelmet.gltf")
        helmet3.clear_material()
        helmet3.clear_texture()
        helmet3.setTexture(TextureStage.getDefault(), base_color)
        helmet3.setTexture(normal_stage, normal_map)
        helmet3.setTexture(ao_stage, ao_map)
        helmet3.setTexture(metalrough_stage, metalrough_map)
        helmet3.set_shader_auto()
        helmet3.reparent_to(self.render)
        helmet3.set_pos(2, 10, 0)
        create_label("Base + AO", Vec3(2, 10, 3))

        # === Helmet 4: Full PBR glTF as-is ===
        helmet4 = self.loader.load_model("glTF/DamagedHelmet.gltf")
        helmet4.reparent_to(self.render)
        helmet4.set_pos(6, 10, 0)
        create_label("Full PBR", Vec3(6, 10, 3))

        # Create a simple plane using CardMaker
        cm = CardMaker("ground")
        cm.set_frame(-10, 10, -10, 10)  # X and Y size of the plane
        ground = self.render.attach_new_node(cm.generate())

        # Position and orient the plane
        ground.set_pos(0, 0, -1.75)  # Adjust Z to sit under the helmet
        ground.set_hpr(0, -90, 0)    # Rotate to lie flat

        # Give it a neutral gray color
        ground.set_color(1, 0, 0, 1)

        # Optional: receive shadows (if you add lights later)
        ground.set_shader_auto()

        # Create a directional light
        dlight = DirectionalLight('dlight')
        dlight.set_color((1.0, 1.0, 1.0, 1))  # White light

        # Attach it to the scene
        dlight_node = self.render.attach_new_node(dlight)

        # Point it toward the helmet
        dlight_node.set_hpr(-45, -45, 0)  # Heading, pitch, roll

        # Alternatively: aim at origin
        dlight_node.look_at(0, 0, 0)

        # Apply the light to the scene
        self.render.set_light(dlight_node)

         # Create ambient light
        ambient_light = AmbientLight('ambient')
        ambient_light.set_color((0.1, 0.1, 0.1, 1))  # Soft gray ambient light

        # Attach it to the scene
        ambient_light_node = self.render.attach_new_node(ambient_light)

        # Apply ambient light to the scene
        self.render.set_light(ambient_light_node)

        # === Camera control setup ===
        self.disableMouse()

        props = WindowProperties()
        props.setCursorHidden(True)
        props.setMouseMode(WindowProperties.M_confined)  # Or M_relative for relative movement
        self.win.requestProperties(props)

        self.speed = 10
        self.mouse_sensitivity = 0.2
        self.pitch = 0
        self.yaw = 0
        self.prev_mouse_pos = None

        self.keys = {"w": False, "a": False, "s": False, "d": False, "q": False, "e": False}
        for key in self.keys:
            self.accept(key, self.set_key, [key, True])
            self.accept(f"{key}-up", self.set_key, [key, False])

        self.accept("escape", self.userExit)

        # Camera task
        self.task_mgr.add(self.update_camera, "UpdateCamera")

    def set_key(self, key, value):
        self.keys[key] = value

    def update_camera(self, task):
        dt = globalClock.getDt() # type: ignore

        # Move camera
        direction = Vec3()
        quat = self.camera.getQuat()
        if self.keys["w"]:
            direction += quat.getForward()
        if self.keys["s"]:
            direction -= quat.getForward()
        if self.keys["a"]:
            direction -= quat.getRight()
        if self.keys["d"]:
            direction += quat.getRight()
        if self.keys["q"]:
            direction += quat.getUp()
        if self.keys["e"]:
            direction -= quat.getUp()

        self.camera.setPos(self.camera.getPos() + direction * self.speed * dt)

        # Mouse look
        if self.mouseWatcherNode.hasMouse():
            mouse_x = self.win.getPointer(0).getX()
            mouse_y = self.win.getPointer(0).getY()

            if self.prev_mouse_pos is not None:
                dx = mouse_x - self.prev_mouse_pos[0]
                dy = mouse_y - self.prev_mouse_pos[1]

                self.yaw -= dx * self.mouse_sensitivity
                self.pitch -= dy * self.mouse_sensitivity
                self.pitch = max(-90, min(90, self.pitch))

                self.camera.setHpr(self.yaw, self.pitch, 0)

            # Re-center
            center_x = self.win.getXSize() // 2
            center_y = self.win.getYSize() // 2
            self.win.movePointer(0, center_x, center_y)
            self.prev_mouse_pos = (center_x, center_y)

        return Task.cont


app = MyApp()
app.run()