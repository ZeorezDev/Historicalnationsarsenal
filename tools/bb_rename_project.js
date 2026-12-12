// execute_script body: rename the open project, its geometry and its first texture to params.id.
Project.name = params.id;
if ('geometry_name' in Project) Project.geometry_name = params.id;
if (Texture.all[0]) { Texture.all[0].name = params.id; }
return {name: Project.name, geometry: Project.geometry_name, textures: Texture.all.map(t => t.name)};
