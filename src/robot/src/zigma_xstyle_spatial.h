/* X-Style MultipleMap singleton 0x9a970; employer getter 0x1478f4;
 * publisher 0x9aad4 -> 0x6887c. A retained native reference, not current
 * localization, a measured pose, or proof of alignment to a saved raster. */
static cJSON *xstyle_map_reference(int fd,const struct navigation_profile *profile){
 if(!profile||strcmp(profile->sha256,"dc9fb51d8858cdd83856faf0ab889edb588c0ded3a39f6b70b27aafbe4fcfade"))return NULL;
 unsigned char guard=0,again=0;uint32_t id=0,id_again=0;
 if(!memory_read(fd,0x6299e8,&guard,1)||guard!=1||
    !memory_read(fd,0x6299ec+0x44,&id,4)||!memory_read(fd,0x6299ec+0x44,&id_again,4)||
    !memory_read(fd,0x6299e8,&again,1)||again!=guard||id!=id_again||!id||id>INT32_MAX)return NULL;
 cJSON *o=cJSON_CreateObject();char text[16];snprintf(text,sizeof text,"%u",id);
 cJSON_AddStringToObject(o,"id",text);cJSON_AddStringToObject(o,"source","native_multiple_map_cache");
 cJSON_AddNullToObject(o,"saved_file_id");cJSON_AddBoolToObject(o,"saved_map_aligned",false);
 cJSON_AddNullToObject(o,"map_valid");cJSON_AddNullToObject(o,"relocalized");
 cJSON_AddBoolToObject(o,"pose_available",false);cJSON_AddNullToObject(o,"pose");
 cJSON_AddBoolToObject(o,"live",false);cJSON_AddNullToObject(o,"measured_at");cJSON_AddNumberToObject(o,"cache_read_at",time(NULL));
 return o;
}
